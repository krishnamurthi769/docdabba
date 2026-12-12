"""Render film_v3.html to MP4 with an original score (composed here in code, so no licence needed) and sound effects.

python render_v3.py   -> only_amma_knows_v3_9x16.mp4
"""
import os, subprocess, wave

import imageio_ffmpeg
import numpy as np
from playwright.sync_api import sync_playwright
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "file:///" + HERE.replace("\\", "/") + "/film_v3.html?still"
FPS, DUR, SR = 30, 27.5, 48000
FF = imageio_ffmpeg.get_ffmpeg_exe()
rng = np.random.default_rng(7)
N = int(DUR * SR)


def T(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, order=2): return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)
def hz(n): return 440 * 2 ** ((n - 69) / 12)  # midi -> Hz
def add(buf, t0, x, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf): return
    x = x[: len(buf) - i]; buf[i:i + len(x)] += x * g


# ------------------------------------------------------------------ instruments
def kick():
    t = T(.45); f = 45 + 110 * np.exp(-t * 28); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def snare():
    t = T(.25); return filt(rng.normal(0, 1, len(t)), "bandpass", [1200, 6000]) * np.exp(-t * 22) * .8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * .4
def hat(open_=False):
    t = T(.18 if open_ else .05); return filt(rng.normal(0, 1, len(t)), "highpass", 7000) * np.exp(-t * (18 if open_ else 90)) * .35
def keys(notes, d):  # soft electric-piano chord
    t = T(d); env = np.minimum(1, t / .02) * np.exp(-t * 1.3); out = 0
    for n in notes:
        f = hz(n); out = out + (np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4) + .1 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 7))
    return out / len(notes) * env * (1 + .08 * np.sin(2 * np.pi * 5 * t))
def bass(n, d):
    t = T(d); f = hz(n); env = np.minimum(1, t / .01) * np.exp(-t * 2.2)
    return filt(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t), "lowpass", 400) * env
def pluck(n, d, damp=.996):  # Karplus-Strong string, a little like a veena/guitar
    f = hz(n); P = int(SR / f); buf = rng.uniform(-1, 1, P); out = np.empty(int(d * SR))
    for i in range(len(out)):
        j = i % P; out[i] = buf[j]; buf[j] = damp * .5 * (buf[j] + buf[(j + 1) % P])
    return filt(out, "lowpass", 3500)
def pad(notes, d, att=.8):
    t = T(d); env = np.minimum(1, t / att) * np.minimum(1, (d - t) / .8); out = 0
    for n in notes:
        for det in (-.07, .07):
            out = out + np.sin(2 * np.pi * hz(n + det) * t)
    return filt(out / (2 * len(notes)), "lowpass", 1800) * env
def crackle(d):
    t = T(d); x = filt(rng.normal(0, .015, len(t)), "bandpass", [800, 5000])
    k = rng.random(len(t)) < 6 / SR * 10; x[k] += rng.uniform(-.5, .5, k.sum()); return x


# ------------------------------------------------------------------ score
music = np.zeros(N, np.float32)
# hook: a low riser into the groove
t = T(2.4); add(music, 0, filt(rng.normal(0, 1, len(t)), "bandpass", [200, 2000]) * (t / 2.4) ** 3 * .25 + np.sin(2 * np.pi * (40 + 25 * t / 2.4) * t) * (t / 2.4) * .3)
# groove: 100 BPM lo-fi, beats from 2.2 s (notifications land on beats)
B = .6; G0 = 2.2
groove = np.zeros(N, np.float32)
CH = [([57, 60, 64, 67], 45), ([53, 57, 60, 64], 41), ([48, 52, 55, 59], 36), ([55, 59, 62, 64], 43)]  # Am7 Fmaj7 Cmaj7 G6
k = 0
while G0 + k * B < 7.6:
    tb = G0 + k * B; beat = k % 4
    if beat in (0, 2): add(groove, tb, kick(), .9)
    if beat in (1, 3): add(groove, tb + .01, snare(), .45)
    add(groove, tb, hat(), .5); add(groove, tb + B / 2 + .03, hat(beat == 3), .4)
    if beat == 0:
        notes, root = CH[(k // 4) % 4]; add(groove, tb, keys(notes, 2.4), .32); add(groove, tb, bass(root, 1.1), .5); add(groove, tb + 2 * B, bass(root, 1.0), .4)
    if beat == 2: add(groove, tb + B / 2, keys(CH[(k // 4) % 4][0][1:], .5), .15)
    k += 1
# duck the groove under the joke (zoom), then tape-stop at 7.5
env = np.ones(N, np.float32); tt = np.arange(N) / SR
env[(tt > 3.85) & (tt < 5.25)] = .55
groove *= env
a, b = int(7.48 * SR), int(7.95 * SR); seg = groove[a:b].copy(); groove[a:] = 0
rate = np.linspace(1, 0, len(seg)) ** 1.3; idx = np.cumsum(rate); idx = idx[idx < len(seg) - 1]
groove[a:a + len(idx)] = np.interp(idx, np.arange(len(seg)), seg) * np.linspace(1, 0, len(idx))
music += groove
add(music, 2.2, crackle(15.3), 1.0)
# receipt: one soft bass note
add(music, 7.95, bass(33, 1.6), .45)
# chat: tender plucks over a slow pad (A minor pentatonic)
for i, (ch, t0) in enumerate([([57, 60, 64], 9.6), ([53, 57, 60], 11.6), ([48, 52, 55], 13.6), ([55, 59, 62], 15.6)]):
    add(music, t0, pad(ch, 2.3), .22)
mel = [(9.9, 76), (10.5, 72), (11.1, 74), (11.7, 69), (13.0, 72), (13.6, 67), (14.2, 69), (15.0, 64), (15.8, 72), (16.4, 69), (17.0, 67)]
for t0, n in mel:
    add(music, t0, pluck(n, 1.6), .28)
# truth: a swelling chord under the heartbeat
add(music, 17.45, pad([41, 53, 57, 60, 65], 2.9, att=1.6), .32)
# resolve: warm major arpeggio + chord at the reveal
add(music, 23.0, kick(), .6); add(music, 23.0, pad([48, 55, 60, 64, 67, 71], 4.5, att=.6), .3)
for i, n in enumerate([60, 64, 67, 72, 76, 79, 76, 72]):
    add(music, 23.15 + i * .3, pluck(n, 1.8, .997), .26)
add(music, 25.3, kick(), .5); add(music, 25.3, bass(36, 2.0), .45)
t = T(1.5); music[-len(t):] *= np.linspace(1, 0, len(t)).astype(np.float32)


# ------------------------------------------------------------------ sound effects
def sfx(kind):
    if kind == "beep": t = T(.09); return np.sign(np.sin(2 * np.pi * 2700 * t)) * .12
    if kind == "hit": t = T(.4); return np.sin(2 * np.pi * 60 * t) * np.exp(-t * 10) + filt(rng.normal(0, 1, len(t)), "lowpass", 3000) * np.exp(-t * 40) * .4
    if kind == "ping": t = T(.5); return (np.sin(2 * np.pi * 1568 * t) * (t < .12) + np.sin(2 * np.pi * 2093 * t) * (t >= .1)) * np.exp(-t * 9) * .32
    if kind == "buzz": t = T(.25); return np.sign(np.sin(2 * np.pi * 150 * t)) * np.exp(-t * 8) * .07
    if kind == "zoom": t = T(.35); return filt(rng.normal(0, 1, len(t)), "bandpass", [300, 3000]) * (t / .35) ** 2 * .7
    if kind == "pen": t = T(.45); return filt(rng.normal(0, 1, len(t)), "bandpass", [2500, 7000]) * (np.abs(np.sin(2 * np.pi * 9 * t)) ** 3) * .25
    if kind == "marker": t = T(.3); return (filt(rng.normal(0, 1, len(t)), "bandpass", [1500, 4000]) + np.sin(2 * np.pi * 1900 * t) * .3) * np.sin(np.pi * t / .3) * .25
    if kind == "boing": t = T(.4); f = 300 + 250 * np.sin(2 * np.pi * 7 * t) * np.exp(-t * 6); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * .3
    if kind == "printer":
        t = T(.6); return filt(np.sign(np.sin(2 * np.pi * 90 * t)) * (1 + np.sign(np.sin(2 * np.pi * 14 * t))) / 2, "bandpass", [300, 3000]) * .2
    if kind == "tick": t = T(.04); return rng.normal(0, 1, len(t)) * np.exp(-t * 150) * .3
    if kind == "swoosh": t = T(.35); return filt(rng.normal(0, 1, len(t)), "bandpass", [400, 5000]) * np.sin(np.pi * t / .35) ** 2 * .8
    if kind == "pop": t = T(.12); f = 500 + 900 * t / .12; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30) * .4
    if kind == "send": t = T(.15); f = 900 - 500 * t / .15; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25) * .35
    if kind == "tap": t = T(.03); return rng.normal(0, 1, len(t)) * np.exp(-t * 260) * .16
    if kind == "voice":  # muffled voice-note blips; the words are on screen
        t = T(1.5); env = np.abs(np.sin(2 * np.pi * 3.1 * t + np.sin(2 * np.pi * .9 * t) * 2)) ** 2
        return filt(rng.normal(0, 1, len(t)), "bandpass", [250, 1400]) * env * .3
    if kind == "chime": t = T(2.5); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (1.4 + i)) / (i + 1) for i, f in enumerate((1318.5, 1975.5, 2637))) * .22
    if kind == "clink": t = T(1.6); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2380, 3), (3570, 4), (5120, 6), (6900, 8))) * .12
    return np.zeros(1)


with sync_playwright() as p:
    br = p.chromium.launch(channel="chrome")
    pg = br.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(URL); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(600)
    fx = np.zeros(N, np.float32)
    for kind, t0 in pg.evaluate("window.SFX"):
        add(fx, t0, sfx(kind).astype(np.float32))
    # room tone (fan) under the phone scenes, heartbeat under the truth
    t = T(15.05); add(fx, 2.4, filt(rng.normal(0, 1, len(t)), "lowpass", 300) * (1 + .3 * np.sin(2 * np.pi * 3.2 * t)) * .05)
    for k in range(3):
        bt = T(.6); h = np.sin(2 * np.pi * 52 * bt) * np.exp(-bt * 16); add(fx, 18.25 + k * .9, h, .8); add(fx, 18.43 + k * .9, h, .55)
    mix = music * .75 + fx
    mix = np.tanh(mix * 1.2) / np.tanh(1.2)
    mix = mix / (np.abs(mix).max() + 1e-9) * .92
    wav = os.path.join(HERE, "_mix.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    out = os.path.join(HERE, "only_amma_knows_v3_9x16.mp4")
    ff = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                           "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        pg.evaluate(f"render({i / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
    ff.stdin.close(); ff.wait(); br.close(); os.remove(wav)
    print("wrote", out)
