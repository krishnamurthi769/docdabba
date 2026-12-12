"""Cuts round PNG stickers from the website's food photos, for printing on the delivery bag in the rider poster.
The photos are credited in credits.txt; they come from frontend/public/images (see frontend/lib/credits.ts)."""
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent.parent / "frontend" / "public" / "images"
OUT = HERE / "food"
SIZE = 360

# file: (centre x, centre y, crop side), in the photo's own pixels
CROPS = {
    "food-palak-dal.jpg": (585, 446, 700),
    "stage-2-idli.jpg": (600, 560, 1100),
    "food-papaya.jpg": (560, 450, 820),
    "stage-1-soup.jpg": (700, 760, 980),
}

for name, (cx, cy, side) in CROPS.items():
    im = Image.open(SRC / name).convert("RGB")
    h = side // 2
    im = im.crop((cx - h, cy - h, cx + h, cy + h)).resize((SIZE * 2, SIZE * 2), Image.LANCZOS)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, im.width - 1, im.height - 1), fill=255)
    im = im.convert("RGBA")
    im.putalpha(mask)
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    im.save(OUT / name.replace(".jpg", ".png"))
    print("wrote", name.replace(".jpg", ".png"))
