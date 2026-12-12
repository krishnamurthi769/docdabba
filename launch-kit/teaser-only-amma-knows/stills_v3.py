import os, sys
from playwright.sync_api import sync_playwright
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
ts = [float(x) for x in sys.argv[1].split(",")]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto("file:///" + H.replace("\\", "/") + "/film_v3.html?still"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
    ims = []
    for t in ts:
        pg.evaluate(f"render({t})"); f = os.path.join(H, "_s.png"); pg.screenshot(path=f); ims.append(Image.open(f).resize((300, 533)).copy())
    b.close(); os.remove(os.path.join(H, "_s.png"))
cols = 6; W = Image.new("RGB", (cols * 300, ((len(ims) + cols - 1) // cols) * 533))
for i, im in enumerate(ims): W.paste(im, ((i % cols) * 300, (i // cols) * 533))
W.save(sys.argv[2])
