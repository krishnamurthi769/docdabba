"""Teaser v4 "Two words": real photos + voice-over + licensed music + SFX at -8 dB.

python render.py            -> two_words_9x16.mp4
python render.py stills     -> stills.png (contact sheet to check the layout, no video)

Voice: put ONE recording at voice/full.(wav|mp3|m4a) with ~1 s silence between the 9 lines (it is split automatically),
or nine files voice/v01 ... v09. A full.* file wins over v01..v09. Scene and word timings follow the recording.
Script: VOICE-SCRIPT.md.
"""
import json, os, subprocess, sys, wave

import imageio_ffmpeg
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve

NOVOICE = "novoice" in sys.argv  # python render.py novoice -> text + music + sfx only
sys.argv = [a for a in sys.argv if a != "novoice"]
HERE = os.path.dirname(os.path.abspath(__file__))
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR, FPS = 48000, 30
rng = np.random.default_rng(11)

VOICE_PEAK = 0.89                        # about -1 dBFS
SFX_PEAK = VOICE_PEAK * 10 ** (-8 / 20)  # sound effects 8 dB under the voice
MUSIC_OPEN, MUSIC_UNDER = 10 ** (-9 / 20), 10 ** (-19 / 20)  # music alone / music under the voice (relative to voice peak)
MUSIC_OFFSET = 2.5                       # seconds into "Chai At Dawn": soft intro under the problem, the lift lands on "someone who loves you"

LINES = json.load(open(os.path.join(HERE, "lines.json"), encoding="utf-8"))
CAPS = {  # what is printed on screen (the guide voice needs "two A M" spelled out, the caption does not)
    "v01": "When you leave the hospital, they give you *two* *things.*",
    "v02": "*Tablets…* with exact timings.",
    "v03": "And two words. *“Light* *food.”*",
    "v04": "At *2* *AM,* your phone can bring you *biryani.*",
    "v05": "But not one bowl of *ganji.*",
    "v06": "Because ganji isn’t made in *restaurants.*",
    "v07": "It’s made by someone who *loves* *you.*",
    "v08": "Soon… she’ll make it for *you* *too.*",
    "v09": "Something *warm* is coming.",
}
GAP_AFTER = {"v01": .5, "v02": .45, "v03": .95, "v04": .6, "v05": 1.05, "v06": .4, "v07": .65, "v08": .7, "v09": .3}
ROT = {"v05": "big", "v09": "big"}  # these two lines get the big centred treatment


def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)
def T(d): return np.arange(int(d * SR)) / SR
def add(buf, t0, x, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf) or i < 0: return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x * g


def read_wav(path):
    with wave.open(path) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        x = np.frombuffer(w.readframes(w.getnframes()), {2: np.int16, 4: np.int32}[sw]).astype(np.float64)
    x = x.reshape(-1, ch).mean(1) / (2 ** (8 * sw - 1))
    if sr != SR:
        g = np.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g)
    return x


# ------------------------------------------------------------------ voice: load (one file or nine), split, trim
def load_audio(path):
    if path.lower().endswith(".wav"):
        try: return read_wav(path)
        except Exception: pass
    tmp = os.path.join(HERE, "_v.wav")
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), tmp], check=True)
    x = read_wav(tmp); os.remove(tmp); return x


def find(stem):
    for ext in (".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac"):
        f = os.path.join(HERE, "voice", stem + ext)
        if os.path.exists(f): return f


def split_full(x, n):
    """Cut one recording into n lines at its n-1 longest silences."""
    k = int(.02 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same"))
    loud = e > max(e.max() * .03, 1e-4)
    idx = np.where(loud)[0]; a0, b0 = idx[0], idx[-1]
    gaps, i = [], a0
    while i < b0:  # silent runs inside the speech
        if not loud[i]:
            j = i
            while j < b0 and not loud[j]: j += 1
            gaps.append((j - i, i, j)); i = j
        else: i += 1
    cuts = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
    if len(cuts) < n - 1: raise SystemExit(f"Found only {len(cuts)+1} lines in voice/full; need {n}. Leave ~1 s silence between lines.")
    bounds = [a0] + [c for g in cuts for c in ((g[1] + g[2]) // 2,) ] + [b0]
    return [x[bounds[i]:bounds[i + 1]] for i in range(n)]


def trim(x):
    x = filt(x, "highpass", 85)
    on = np.where(np.abs(x) > np.abs(x).max() * .04)[0]
    a, b = max(0, on[0] - int(.04 * SR)), min(len(x), on[-1] + int(.12 * SR))
    x = x[a:b].copy(); x *= np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (.01 * SR))
    return x


full = find("full")
if NOVOICE:
    parts = None; print("no voice: text carries the story, music leads")
elif full:
    parts = split_full(load_audio(full), len(LINES)); print("voice: split", os.path.basename(full), "into", len(parts), "lines")
else:
    parts = [load_audio(find(l["id"])) for l in LINES]; print("voice: using v01..v09")
voice = {l["id"]: trim(x) for l, x in zip(LINES, parts)} if parts else {}

t, VO = .55, []
for l in LINES:
    if NOVOICE:  # words reveal at a readable pace, then the line holds so it can be read
        nw = len(CAPS[l["id"]].split()); d, hold = .2 * nw + .35, .17 * nw + 1.0
        gap = hold + .25 + (.5 if l["id"] in ("v05", "v03") else 0)
    else:
        d, hold = len(voice[l["id"]]) / SR, .75
        gap = GAP_AFTER[l["id"]]
    VO.append({"id": l["id"], "s": round(t, 3), "d": round(d, 3), "hold": round(hold, 3), "text": CAPS[l["id"]], "look": ROT.get(l["id"], "")})
    t += d + gap
V = {v["id"]: v for v in VO}
s, e = (lambda k: V[k]["s"]), (lambda k: V[k]["s"] + V[k]["d"] + (V[k]["hold"] - .5 if NOVOICE else 0))
cuts = [("corridor", 0), ("tablets", s("v02") - .15), ("doctor", s("v03") - .15), ("scooter", s("v04") - .1),
        ("biryani", s("v04") + V["v04"]["d"] * .62), ("bowl", s("v05") - .2), ("pot", s("v06") - .1),
        ("woman", e("v06") + .25), ("kanji", s("v08") - .15), ("carrier", s("v09") - .15), ("tiffin", s("v09") + 1.1)]
END_A = e("v09") + .35
DUR = round(END_A + 3.7, 2)
SC = [{"id": c, "a": round(a, 3), "b": round(cuts[i + 1][1] if i + 1 < len(cuts) else DUR + 1, 3)} for i, (c, a) in enumerate(cuts)]
N = int(DUR * SR)

html = open(os.path.join(HERE, "film.template.html"), encoding="utf-8").read().replace(
    "/*TIMELINE*/", f"const VO={json.dumps(VO, ensure_ascii=False)};const V=Object.fromEntries(VO.map(v=>[v.id,v]));"
                    f"const SC={json.dumps(SC)};const END={{a:{END_A:.3f}}};const DUR={DUR};")
open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(html)
URL = "file:///" + HERE.replace("\\", "/") + "/film.html?still"
A = {c["id"]: c["a"] for c in SC}


# ------------------------------------------------------------------ sound effects (each one normalised, then set to -8 dB under the voice)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def sfx(kind):
    if kind == "whoosh": t = T(.5); return filt(rng.normal(0, 1, len(t)), "bandpass", [300, 4000]) * np.sin(np.pi * t / .5) ** 3
    if kind == "softcut": t = T(.35); return filt(rng.normal(0, 1, len(t)), "bandpass", [200, 1600]) * np.sin(np.pi * t / .35) ** 2 * .5
    if kind == "tick":  # biro tick on paper
        t = T(.22); return filt(rng.normal(0, 1, len(t)), "bandpass", [2000, 7000]) * np.exp(-((t - .06) / .03) ** 2) + filt(rng.normal(0, 1, len(t)), "bandpass", [2000, 6000]) * np.exp(-((t - .15) / .02) ** 2) * .7
    if kind == "pen":  # scribble
        t = T(.95); return filt(rng.normal(0, 1, len(t)), "bandpass", [2200, 7500]) * np.abs(np.sin(2 * np.pi * 6.5 * t)) ** 2 * np.sin(np.pi * t / .95)
    if kind == "circle": t = T(.5); return filt(rng.normal(0, 1, len(t)), "bandpass", [1800, 6000]) * np.sin(np.pi * t / .5)
    if kind == "ping": t = T(.6); return (np.sin(2 * np.pi * 1568 * t) * (t < .11) + np.sin(2 * np.pi * 2093 * t) * (t >= .1)) * np.exp(-t * 8)
    if kind == "scooter":  # a two-wheeler passing (doppler)
        t = T(1.6); f = 95 + 40 * np.tanh((.8 - t) * 4); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .5 * rng.normal(0, 1, len(t))
        return filt(x, "lowpass", 1400) * np.exp(-((t - .8) / .45) ** 2)
    if kind == "pop": t = T(.14); f = 500 + 900 * t / .14; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
    if kind == "spoon":  # steel spoon tapping an empty bowl
        t = T(1.4); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1870, 4), (2960, 6), (4410, 9))) * (1 - np.exp(-t * 900))
    if kind == "lighter":  # gas stove knob click + burner catching
        t = T(1.2); click = rng.normal(0, 1, len(t)) * np.exp(-t * 300)
        whump = filt(rng.normal(0, 1, len(t)), "lowpass", 500) * np.exp(-((t - .18) / .12) ** 2) * 1.5
        return click + whump
    if kind == "ladle": t = T(1.2); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1240, 5), (2010, 7), (3330, 10))) * (1 - np.exp(-t * 900))
    if kind == "latch":  # steel dabba clip snapping shut
        t = T(.5); return rng.normal(0, 1, len(t)) * np.exp(-t * 120) + sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 12) for f in (2380, 3570, 5120)) * .5
    if kind == "chime": t = T(2.6); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (1.3 + i)) / (i + 1) for i, f in enumerate((1318.5, 1975.5, 2637)))
    return np.zeros(10)


EVENTS = [("softcut", A["tablets"] - .1), ("tick", A["tablets"] + .55), ("tick", A["tablets"] + .95), ("tick", A["tablets"] + 1.35),
          ("softcut", A["doctor"] - .1), ("pen", s("v03") + 1.3), ("circle", s("v03") + 2.2),
          ("whoosh", A["scooter"] - .25), ("scooter", A["scooter"]), ("ping", A["scooter"] + .4),
          ("whoosh", A["biryani"] - .2), ("pop", A["biryani"] + .25),
          ("spoon", A["bowl"] + 1.1),
          ("lighter", A["pot"] + .15), ("ladle", A["woman"] + 1.4),
          ("softcut", A["kanji"] - .1), ("softcut", A["carrier"] - .1), ("latch", A["tiffin"] + .35), ("chime", END_A + .2)]
fx = np.zeros(N)
for kind, t0 in EVENTS:
    add(fx, t0, norm(sfx(kind)) * SFX_PEAK)
# beds (well under the -8 dB effects): hospital air-con, city night, simmering pot
add(fx, 0, filt(rng.normal(0, 1, int(A["scooter"] * SR)), "lowpass", 400) * SFX_PEAK * .12)
d = A["bowl"] - A["scooter"]; add(fx, A["scooter"], filt(rng.normal(0, 1, int(d * SR)), "bandpass", [100, 1500]) * SFX_PEAK * .14)
d = A["kanji"] - A["pot"]; tt = T(d)
bub = filt(rng.normal(0, 1, len(tt)) * (rng.random(len(tt)) < 30 / SR * 8), "bandpass", [300, 1800])
add(fx, A["pot"] + .3, (bub * 2 + filt(rng.normal(0, 1, len(tt)), "bandpass", [2000, 8000]) * .25) * np.minimum(1, tt / .6) * np.minimum(1, (d - tt) / .8) * SFX_PEAK * .35)

# ------------------------------------------------------------------ voice track (with a small, warm room so it doesn't sound dry)
vo = np.zeros(N)
for v in VO:
    if v["id"] in voice: add(vo, v["s"], voice[v["id"]])
vo = vo / (np.abs(vo).max() + 1e-9) * VOICE_PEAK
ir_t = T(.35); ir = filt(rng.normal(0, 1, len(ir_t)), "lowpass", 3500) * np.exp(-ir_t * 16); ir[0] = 0
room = fftconvolve(vo, ir)[:N]; vo = vo + room / (np.abs(room).max() + 1e-9) * VOICE_PEAK * .07
vo = vo + filt(vo, "lowpass", 250) * .15  # a touch of chest

# ------------------------------------------------------------------ music: licensed track, ducked under the voice, dropped for "one bowl of ganji"
mw = os.path.join(HERE, "_music.wav")
subprocess.run([FF, "-y", "-loglevel", "error", "-ss", str(MUSIC_OFFSET), "-t", str(DUR + .5), "-i", os.path.join(HERE, "assets", "music_chai_at_dawn.mp3"),
                "-ac", "1", "-ar", str(SR), mw], check=True)
mus = read_wav(mw); os.remove(mw)
mus = np.pad(mus, (0, max(0, N - len(mus))))[:N]
mus = mus / (np.sqrt(np.mean(mus[int(19 * SR):int(30 * SR)] ** 2)) + 1e-9) * .25  # loudness set on the full part of the track
talk = np.zeros(N)
for v in (VO if not NOVOICE else []):
    talk[int((v["s"] - .12) * SR):int((v["s"] + v["d"] + .15) * SR)] = 1
k = int(.18 * SR); talk = np.convolve(talk, np.ones(k) / k, "same")
gain = MUSIC_OPEN + (MUSIC_UNDER - MUSIC_OPEN) * talk
tt = np.arange(N) / SR
drop = np.clip(1 - (tt - (A["bowl"] - .05)) / .25, 0, 1) + np.clip((tt - (A["pot"] - .4)) / 1.2, 0, 1)  # music falls out on the empty bowl, returns with the stove
gain *= np.clip(drop, .04, 1)
gain *= np.minimum(1, tt / .8) * np.clip((DUR - tt) / 2.2, 0, 1)
mus = mus * gain
if NOVOICE:  # music is the lead: its peak takes the voice's place, effects stay 8 dB under it
    mus = mus / (np.abs(mus).max() + 1e-9) * VOICE_PEAK

mix = vo + mus + fx
mix = np.tanh(mix * 1.05) / np.tanh(1.05)
mix = mix / (np.abs(mix).max() + 1e-9) * .93


def lufs_ish(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
print(f"duration {DUR}s | voice {lufs_ish(vo[vo != 0]) if vo.any() else float('nan'):.1f} dB rms | music {lufs_ish(mus):.1f} | sfx peak {20*np.log10(SFX_PEAK/VOICE_PEAK):.1f} dB vs {'music' if NOVOICE else 'voice'}")

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    br = p.chromium.launch(channel="chrome")
    pg = br.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(URL); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(800)
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        from PIL import Image
        import io
        ts = [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [c["a"] + .9 for c in SC] + [DUR - .3]
        ims = []
        for x in ts:
            pg.evaluate(f"render({x})"); ims.append(Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=80))).resize((270, 480)))
        cols = 6; sheet = Image.new("RGB", (270 * cols, 480 * ((len(ims) + cols - 1) // cols)), "white")
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "stills.png"); sheet.save(out); print("wrote", out, ts); br.close(); sys.exit()
    wav = os.path.join(HERE, "_mix.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    out = os.path.join(HERE, "two_words_novoice_9x16.mp4" if NOVOICE else "two_words_9x16.mp4")
    ff = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                           "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        pg.evaluate(f"render({i / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
    ff.stdin.close(); ff.wait(); br.close(); os.remove(wav)
    print("wrote", out)
