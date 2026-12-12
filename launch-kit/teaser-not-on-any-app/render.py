"""Render teaser.html to a 9:16 MP4 with original sound design (no licensed audio).

python render.py stills  -> check_*.png
python render.py         -> teaser_0_results_9x16.mp4
"""
import os, subprocess, sys, wave

import imageio_ffmpeg
import numpy as np
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "file:///" + HERE.replace("\\", "/") + "/teaser.html?still"
FPS, DUR, SR = 30, 22.0, 48000
FF = imageio_ffmpeg.get_ffmpeg_exe()
rng = np.random.default_rng(11)


def T(d):
    return np.arange(int(d * SR)) / SR


def lp(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def snd(kind):
    if kind == "key":
        t = T(.035); return (rng.normal(0, 1, len(t)) * np.exp(-t * 220) + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 300) * .4) * .35
    if kind == "pop":
        t = T(.12); f = 500 + 900 * t / .12; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * .45
    if kind == "hit":
        t = T(.35); return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12) + lp(rng.normal(0, 1, len(t)), 4) * np.exp(-t * 40) * .5) * .7
    if kind == "thud":
        t = T(.6); return np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6) * .6
    if kind == "buzz":
        t = T(.45); return np.sign(np.sin(2 * np.pi * 110 * t)) * np.exp(-t * 6) * .18
    if kind == "whoosh":
        t = T(.45); return lp(rng.normal(0, 1, len(t)), 30) * np.sin(np.pi * t / .45) ** 2 * 1.4
    if kind == "boom":
        t = T(.7); return (np.sin(2 * np.pi * 48 * t) * np.exp(-t * 5) + lp(rng.normal(0, 1, len(t)), 8) * np.exp(-t * 30) * .4) * .9
    if kind == "pen":
        t = T(1.9); env = (np.abs(np.sin(2 * np.pi * 7 * t)) ** 3) * (t < 1.85)
        return lp(rng.normal(0, 1, len(t)), 3) * env * .12
    if kind == "chime":
        t = T(2.5); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (1.4 + i)) / (i + 1) for i, f in enumerate((1318.5, 1975.5, 2637))) * .25
    if kind == "pad":
        t = T(3.0); env = np.minimum(1, t / .8) * np.minimum(1, (3.0 - t) / .6)
        return sum(np.sin(2 * np.pi * f * t) for f in (196, 246.9, 293.7, 392)) / 4 * env * .35
    return np.zeros(1)


def mix(events):
    a = np.zeros(int(DUR * SR) + SR, np.float32)
    for kind, t0 in events:
        x = snd(kind).astype(np.float32); i = int(t0 * SR)
        a[i:i + len(x)] += x[: len(a) - i]
    # quiet room tone under the "easy" part, then silence for the failures
    t = T(6.2); a[: len(t)] += (lp(rng.normal(0, 1, len(t)), 60) * .03 * np.minimum(1, (6.2 - t) / .4)).astype(np.float32)
    a = a[: int(DUR * SR)]
    a = a / (np.abs(a).max() + 1e-9) * .9
    p = os.path.join(HERE, "_sfx.wav")
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    return p


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(URL); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in (4.5, 16.0, 18.7, 19.5, 20.3, 21.9):
            pg.evaluate(f"render({t})"); pg.screenshot(path=os.path.join(HERE, f"check_{t:04.1f}.png"))
        print("stills done")
    else:
        wav = mix(pg.evaluate("window.SFX"))
        out = os.path.join(HERE, "teaser_0_results_9x16.mp4")
        ff = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium",
                               "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for i in range(int(DUR * FPS)):
            pg.evaluate(f"render({i / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); ff.wait(); os.remove(wav)
        print("wrote", out)
    b.close()
