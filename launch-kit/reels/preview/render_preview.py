"""Render the_plate.html to a 9:16 MP4 animatic with simple sound effects.

python render_preview.py stills   -> check_*.png at key moments
python render_preview.py          -> the_plate_preview_9x16.mp4
"""
import os, subprocess, sys, wave

import imageio_ffmpeg
import numpy as np
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "file:///" + HERE.replace("\\", "/") + "/the_plate.html?still"
FPS, DUR, SR = 30, 22.0, 48000
FF = imageio_ffmpeg.get_ffmpeg_exe()


def sfx():
    n = int(DUR * SR)
    a = np.zeros(n, np.float32)
    rng = np.random.default_rng(3)
    tt = lambda d: np.arange(int(d * SR)) / SR

    def add(t0, x, g=1.0):
        i = int(t0 * SR); a[i:i + len(x)] += (x[: n - i] * g).astype(np.float32)

    def lp(x, k):  # crude low-pass
        return np.convolve(x, np.ones(k) / k, "same")

    def slap():
        t = tt(.18); return lp(rng.normal(0, 1, len(t)), 6) * np.exp(-t * 35)

    def thud():
        t = tt(.2); return np.sin(2 * np.pi * 110 * t) * np.exp(-t * 28) + lp(rng.normal(0, .3, len(t)), 12) * np.exp(-t * 40)

    def swoosh(d=.3):
        t = tt(d); return lp(rng.normal(0, 1, len(t)), 18) * np.sin(np.pi * t / d) ** 2

    def clink(f=2400, d=.9):
        t = tt(d); return sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (5 + 3 * i)) / (i + 1) for i, m in enumerate((1, 1.51, 2.13)))

    def tick():
        t = tt(.04); return rng.normal(0, 1, len(t)) * np.exp(-t * 160)

    def babble(d):
        t = tt(d); env = np.abs(np.sin(2 * np.pi * 5.3 * t + np.sin(2 * np.pi * 1.7 * t) * 3)) ** 2
        return lp(lp(rng.normal(0, 1, len(t)), 14), 6) * env

    add(.3, slap(), .5)
    for t0 in (1.75, 3.25, 6.25, 7.75, 8.2, 9.25, 9.65):
        add(t0, thud(), .45)
    for t0 in (4.8, 7.1):
        add(t0, swoosh(), .35)
    for t0 in (1.6, 3.1, 4.6, 6.1, 7.6):
        add(t0, babble(1.1), .25)          # stand-in for the spoken line
    add(9.0, babble(1.5) + babble(1.5) * .8, .35)
    for t0 in (12.4, 13.0, 13.6):
        add(t0, tick(), .5)
    add(14.0, swoosh(.6), .4)
    add(15.15, clink(), .35)
    add(16.0, clink(3300, .4), .3)
    # soft original pad for the ending
    t = tt(DUR - 17); env = np.minimum(1, t / 1.2) * np.minimum(1, (DUR - 17 - t) / 1.0)
    pad = sum(np.sin(2 * np.pi * f * t) for f in (220, 277.2, 329.6, 440)) / 4 * env
    add(17, pad, .18)
    a = a / (np.abs(a).max() + 1e-9) * .85
    path = os.path.join(HERE, "_sfx.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
    return path


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(URL); pg.wait_for_timeout(800)
    pg.evaluate("document.fonts.ready")
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in (0.8, 2.3, 5.0, 7.2, 8.5, 10.2, 11.5, 13.0, 15.0, 16.8, 19.5):
            pg.evaluate(f"render({t})")
            pg.screenshot(path=os.path.join(HERE, f"check_{t:04.1f}.png"))
        print("stills done")
    else:
        wav = sfx()
        out = os.path.join(HERE, "the_plate_preview_9x16.mp4")
        cmd = [FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
               "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "medium",
               "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            pg.evaluate(f"render({i / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
        ff.stdin.close(); ff.wait()
        os.remove(wav)
        print("wrote", out)
    b.close()
