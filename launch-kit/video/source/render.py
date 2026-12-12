"""Draws every frame of stage_<cut>.html in Chrome and encodes the video with the mixed audio.

python render.py film|short [preview]     preview: a few still frames only
"""
import json, os, subprocess, sys

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

V = os.path.dirname(os.path.abspath(__file__))
CUT = sys.argv[1]
PREVIEW = len(sys.argv) > 2
FPS = 30
W, H = (1920, 1080) if CUT == "film" else (1080, 1920)
tl = json.load(open(f"{V}/timeline_{CUT}.json"))
total = tl["total"] + 0.3
FF = imageio_ffmpeg.get_ffmpeg_exe()
os.makedirs(f"{V}/out", exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    pg.goto("file:///" + f"{V}/stage_{CUT}.html".replace("\\", "/"), wait_until="networkidle")
    pg.evaluate("""async () => { for (const w of [400,500,600,700,800]) await document.fonts.load(w + ' 40px "Plus Jakarta Sans"'); await document.fonts.ready;
        await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = r; i.onerror = r; }))); }""")
    assert pg.evaluate("document.fonts.check('800 40px \"Plus Jakarta Sans\"')"), "brand font did not load"
    assert pg.evaluate("[...document.images].every(i => i.naturalWidth > 0)"), "a screenshot did not load"
    if PREVIEW:
        for s in tl["scenes"]:
            for frac in (0.15, 0.8):
                t = s["start"] + s["dur"] * frac
                pg.evaluate(f"render({t})")
                pg.screenshot(path=f"{V}/out/prev_{CUT}_{s['id']}_{int(frac*100)}.jpg", type="jpeg", quality=80)
        print("preview frames written")
    else:
        out = f"{V}/out/docdabba_{CUT}.mp4"
        cmd = [FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", f"{V}/audio_{CUT}.wav",
               "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        frames = int(total * FPS)
        for i in range(frames):
            pg.evaluate(f"render({i / FPS})")
            enc.stdin.write(pg.screenshot(type="jpeg", quality=94))
            if i % 300 == 0:
                print(f"frame {i}/{frames}", flush=True)
        enc.stdin.close()
        enc.wait()
        print("wrote", out, round(os.path.getsize(out) / 1e6, 1), "MB")
    b.close()
