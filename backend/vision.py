"""Page preparation and the OpenAI calls. Pages exist only in memory and are dropped when the request ends."""
from __future__ import annotations

import base64
import io
import logging
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import openai
import pypdfium2 as pdfium
from openai import OpenAI
from PIL import Image, ImageFilter, ImageMath, ImageOps, ImageStat
from pydantic import ValidationError

import settings
from interpret import interpret
from prompts import EXTRACTION_SYSTEM_PROMPT, EXTRACTION_USER_PROMPT, SECOND_READING_PROMPT
from schemas import PrescriptionExtraction, Reading

log = logging.getLogger("docdabba.vision")
MAX_PIXELS = 50_000_000
MAX_PAGES = 6
WHOLE_EDGE = 1500  # the whole page, for layout
CLOSE_EDGE = 1600  # each close view, for handwriting
# Uploads to the reader are kept small: on a slow line a 2 MB photo takes longer to send than to read.
MAX_PART_BYTES = 170_000


class BadImage(Exception):
    """The upload is not a usable photo or PDF."""


class ReaderNotConfigured(Exception):
    """No API key."""


class ReaderUnavailable(Exception):
    """The vision service failed or returned nothing usable."""


class ReaderBusy(ReaderUnavailable):
    """Too many requests, or the OpenAI account is out of credit."""


# --------------------------------------------------------------------------- opening uploads
def _check(img: Image.Image) -> None:
    if img.width * img.height > MAX_PIXELS:  # checked before decoding
        raise BadImage("The photo has too many pixels. Use a normal camera photo.")
    if min(img.size) < 200:
        raise BadImage("The photo is too small to read. Use at least 200 x 200 pixels.")


def open_photo(raw: bytes) -> Image.Image:
    with Image.open(io.BytesIO(raw), formats=("JPEG", "PNG", "WEBP")) as img:
        _check(img)
        page = ImageOps.exif_transpose(img)
        if page.mode in ("RGBA", "LA", "P"):
            page = page.convert("RGBA")
            white = Image.new("RGB", page.size, "white")
            white.paste(page, mask=page.getchannel("A"))
            page = white
        page = page.convert("L")
        clean = Image.new("L", page.size)  # a fresh image carries no metadata
        clean.paste(page)
        return clean


def open_pdf(raw: bytes, room: int) -> list[Image.Image]:
    try:
        doc = pdfium.PdfDocument(raw)
    except pdfium.PdfiumError as exc:
        if "password" in str(exc).lower():
            raise BadImage("This PDF is locked with a password. Upload an unlocked copy or a photo of it.") from None
        raise BadImage("This PDF could not be opened. Try a photo of it instead.") from None
    try:
        if len(doc) == 0:
            raise BadImage("This PDF has no pages.")
        if len(doc) > room:
            raise BadImage(f"Send up to {MAX_PAGES} pages at a time. Choose the pages with the diagnosis and medicines.")
        pages = []
        for i in range(len(doc)):
            page = doc[i]
            w, h = page.get_size()
            if min(w, h) < 20 or max(w, h) > 5000:
                raise BadImage("A page in this PDF has an unusual size. Try a photo of it instead.")
            bitmap = page.render(scale=min(2200 / max(w, h), 4), grayscale=True)
            pages.append(bitmap.to_pil().convert("L").copy())
        return pages
    finally:
        doc.close()


def open_pages(files: list[bytes]) -> list[Image.Image]:
    if not files:
        raise BadImage("Choose a photo or PDF first.")
    pages: list[Image.Image] = []
    for raw in files:
        if not raw:
            raise BadImage("The file is empty.")
        if len(raw) > settings.MAX_IMAGE_BYTES:
            raise BadImage("The file is larger than 10 MB.")
        try:
            if raw[:1024].lstrip().startswith(b"%PDF"):
                pages += open_pdf(raw, MAX_PAGES - len(pages))
            else:
                pages.append(open_photo(raw))
        except BadImage:
            raise
        except Exception as exc:  # Pillow and pdfium raise many types for damaged or hostile files
            raise BadImage("Upload a clear JPG, PNG, WEBP or PDF.") from exc
        if len(pages) > MAX_PAGES:
            raise BadImage(f"Send up to {MAX_PAGES} pages at a time.")
    return pages


# --------------------------------------------------------------------------- making pages readable
def flatten(gray: Image.Image) -> Image.Image:
    """Remove shadows and paper colour, so ink is dark on an even white page."""
    small = gray.resize((max(1, gray.width // 8), max(1, gray.height // 8)), Image.Resampling.BILINEAR)
    paper = small.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(10)).resize(gray.size, Image.Resampling.BILINEAR)
    level = ImageMath.lambda_eval(
        lambda a: a["convert"](a["min"](a["g"] * 245 / a["max"](a["p"], 24), 255), "L"), g=gray.convert("I"), p=paper.convert("I")
    )
    return level.point(lambda v: 255 if v > 226 else v)


def find_paper(gray: Image.Image) -> tuple[int, int, int, int] | None:
    """
    The sheet in a photo taken from far away: everything brighter than the table along the photo's edges. A shaded or
    busy table only makes the box bigger, so doubt means "use the whole photo". None when the page already fills the frame.
    """
    small = gray.copy()
    small.thumbnail((160, 160), Image.Resampling.BOX)
    small = small.filter(ImageFilter.MedianFilter(5))
    w, h = small.size
    edge = [small.getpixel((x, y)) for x in range(w) for y in (1, h - 2)] + [small.getpixel((x, y)) for y in range(h) for x in (1, w - 2)]
    edge.sort()
    table, spread = edge[len(edge) // 2], edge[int(len(edge) * 0.95)] - edge[int(len(edge) * 0.05)]
    if spread > 40:
        return None
    mark = max(14, spread)
    box = small.point(lambda v: 255 if v - table > mark else 0).getbbox()
    if not box or not 0.03 < (box[2] - box[0]) * (box[3] - box[1]) / (w * h) < 0.6:
        return None
    pad = max(5, round(max(box[2] - box[0], box[3] - box[1]) * 0.08))
    sx, sy = gray.width / w, gray.height / h
    return (
        max(0, int((box[0] - pad) * sx)), max(0, int((box[1] - pad) * sy)),
        min(gray.width, int((box[2] + pad) * sx)), min(gray.height, int((box[3] + pad) * sy)),
    )


def _encode(img: Image.Image, edge: int) -> str:
    img = img.copy()
    img.thumbnail((edge, edge), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    for quality, soften, scale in ((80, 0, 1), (68, 0, 1), (68, 0.8, 1), (60, 0.8, 0.85), (50, 1.0, 0.75), (40, 1.5, 0.6), (30, 2.0, 0.5)):
        part = img.filter(ImageFilter.GaussianBlur(soften)) if soften else img
        if scale < 1:
            part = part.resize((int(part.width * scale), int(part.height * scale)), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        part.save(out, "WEBP", quality=quality, method=2)
        if out.tell() <= MAX_PART_BYTES:
            break
    return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode()


def views(page: Image.Image, cleaned: bool, close: bool) -> list[str]:
    """The whole page, then overlapping close views with enough pixels to read handwriting."""
    whole = page
    box = find_paper(page)
    sheet = page.crop(box) if box else page
    if max(sheet.size) < 1400:  # a small or distant page: enlarge it for the reader
        k = 1400 / max(sheet.size)
        sheet = sheet.resize((int(sheet.width * k), int(sheet.height * k)), Image.Resampling.LANCZOS)
    if ImageStat.Stat(sheet.resize((64, 64))).stddev[0] < 1:
        cleaned = False  # blank or solid colour
    if cleaned:
        sheet = flatten(sheet.filter(ImageFilter.MedianFilter(3)) if max(sheet.size) > 1800 else sheet)
    out = []
    if box:
        out.append(_encode(whole, 1200))
    out.append(_encode(sheet, WHOLE_EDGE))
    if close and max(sheet.size) >= 1700:
        w, h = sheet.size
        if h >= w:
            out += [_encode(sheet.crop((0, 0, w, int(h * 0.56))), CLOSE_EDGE), _encode(sheet.crop((0, int(h * 0.44), w, h)), CLOSE_EDGE)]
        else:
            out += [_encode(sheet.crop((0, 0, int(w * 0.56), h)), CLOSE_EDGE), _encode(sheet.crop((int(w * 0.44), 0, w, h)), CLOSE_EDGE)]
    return out


# --------------------------------------------------------------------------- reading
def _options(model: str) -> dict:
    if model.startswith(("gpt-4", "ft:gpt-4")):
        return {"temperature": 0.0}
    return {"reasoning": {"effort": settings.OPENAI_REASONING_EFFORT}}


def _detail(model: str) -> str:
    return "high" if model.startswith(("gpt-4", "gpt-5.1", "gpt-5.2", "gpt-5-", "o")) else settings.OPENAI_IMAGE_DETAIL


def _ask(client: OpenAI, model: str, pages: list[list[str]], prompt: str) -> Reading:
    content: list[dict] = [{"type": "input_text", "text": prompt}]
    for n, page in enumerate(pages, start=1):
        content.append({"type": "input_text", "text": f"Page {n} of {len(pages)}: whole view, then close views."})
        content += [{"type": "input_image", "image_url": url, "detail": _detail(model)} for url in page]
    response = client.responses.parse(
        model=model,
        store=False,  # do not keep the medical image or the answer in OpenAI's response store
        instructions=EXTRACTION_SYSTEM_PROMPT,
        input=[{"role": "user", "content": content}],
        text_format=Reading,
        max_output_tokens=12_000,
        **_options(model),
    )
    if response.output_parsed is None:
        log.error("reading refused, cut short or empty")
        raise ReaderUnavailable
    return response.output_parsed


def read_once(client: OpenAI, pages: list[list[str]], prompt: str = EXTRACTION_USER_PROMPT) -> Reading:
    """The configured model, then the fallback if that model is gone, busy or broken."""
    models = list(dict.fromkeys(m for m in (settings.OPENAI_MODEL, settings.OPENAI_FALLBACK_MODEL) if m))
    for i, model in enumerate(models):
        try:
            return _ask(client, model, pages, prompt)
        except (openai.AuthenticationError, openai.APIConnectionError) as exc:
            # Another model will not help: the key is wrong or the network is down. The type only, never the text.
            log.error("reading failed: %s", type(exc).__name__)
            raise ReaderUnavailable from None
        except (openai.OpenAIError, ValidationError, ReaderUnavailable) as exc:
            log.error("reading failed on %s: %s", "the main model" if i == 0 else "the fallback model", type(exc).__name__)
            if i == len(models) - 1:
                raise (ReaderBusy if isinstance(exc, openai.RateLimitError) else ReaderUnavailable) from None
    raise ReaderUnavailable


def read_twice(client: OpenAI, pages: list[Image.Image]) -> tuple[Reading, Reading | None]:
    """
    Two independent readings at the same time, from two different preparations of the pages, so one misread letter or one
    cleaning artefact cannot decide the result. The first must succeed; losing the second sends the order to a person.
    """
    close = len(pages) <= 3
    with ThreadPoolExecutor(2) as pool:
        one = pool.submit(read_once, client, [views(p, cleaned=True, close=close) for p in pages])
        two = pool.submit(read_once, client, [views(p, cleaned=False, close=close) for p in pages], SECOND_READING_PROMPT)
        problems = [job.exception() for job in (one, two)]
    if problems[0] and problems[1]:
        raise problems[0]
    for problem in problems:
        if problem and not isinstance(problem, ReaderUnavailable):
            raise problem
    if problems[0] or problems[1]:
        log.warning("only one of two readings finished")
        return (two if problems[0] else one).result(), None
    return one.result(), two.result()


def read_document(files: list[bytes]) -> PrescriptionExtraction:
    pages = open_pages(files)
    if not settings.OPENAI_API_KEY:
        raise ReaderNotConfigured
    client = OpenAI(
        api_key=settings.OPENAI_API_KEY, max_retries=2, timeout=httpx.Timeout(150.0, connect=20.0, write=120.0)
    )
    started = time.monotonic()
    first, second = read_twice(client, pages)
    turn = first.rotate_clockwise
    if turn and len(pages) == 1 and (second is None or second.rotate_clockwise == turn):
        # Taken sideways: straighten it and look again.
        pages = [pages[0].rotate(-turn, expand=True, fillcolor=255)]
        first, second = read_twice(client, pages)
    result = interpret(first, second)
    if second is None:
        result.legibility_score = min(result.legibility_score, 0.7)
        result.uncertainty_notes.append("The second check could not be completed.")
    log.info("read %d page(s) in %.1f s", len(pages), time.monotonic() - started)
    return result
