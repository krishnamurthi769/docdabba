"""Original background music (composed here, so no licence is needed) and the voice track, mixed for one video.

python audio.py film|short  -> audio_<cut>.wav and timeline_<cut>.json
"""
import json, os, sys, wave

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
from script import FILM, SHORT  # noqa: E402

SR = 48000
CUT = sys.argv[1]
SCENES = FILM if CUT == "film" else SHORT
LEAD, TAIL, MIN_SCENE = 0.45, 0.75, 3.0


def load(path):
    w = wave.open(path)
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    x = resample_poly(x, SR, w.getframerate())
    # trim silence at both ends
    on = np.where(np.abs(x) > 0.01)[0]
    return x[max(0, on[0] - 800): on[-1] + 2400] if len(on) else x


def voice_chain(x):
    x = sosfilt(butter(2, 90, "highpass", fs=SR, output="sos"), x)
    # gentle compression: lift quiet syllables, hold peaks
    env = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")) + 1e-6
    gain = np.clip((0.12 / env) ** 0.35, 0.6, 2.2)
    x = x * gain
    return x / (np.abs(x).max() + 1e-9) * 0.89


# ---------------------------------------------------------------- timeline
timeline, voices, t = [], [], 0.0
for s in SCENES:
    v = voice_chain(load(f"{V}/voice/{CUT}_{s['id']}.wav"))
    dur = max(MIN_SCENE, LEAD + len(v) / SR + TAIL)
    if s["kind"] == "end":
        dur += 1.6  # let the logo breathe
    timeline.append({**s, "start": round(t, 3), "dur": round(dur, 3), "voice_start": round(t + LEAD, 3), "voice_dur": round(len(v) / SR, 3)})
    voices.append((t + LEAD, v))
    t += dur
TOTAL = t
n = int(TOTAL * SR) + SR
voice = np.zeros(n, np.float32)
for start, v in voices:
    i = int(start * SR)
    voice[i:i + len(v)] += v

# ---------------------------------------------------------------- music: warm, slow, original
BPM = 88
beat = 60 / BPM
rng = np.random.default_rng(7)
A4 = 440.0


def hz(note):
    return A4 * 2 ** ((note - 69) / 12)


# Dmaj7 - Bm7 - Gmaj7 - A(add9), two bars each
CHORDS = [[50, 57, 61, 66], [47, 54, 57, 62], [43, 50, 54, 59], [45, 52, 57, 59]]
bar = 4 * beat
music = np.zeros(n, np.float32)
tt = np.arange(n) / SR


def add(sig, start):
    i = int(start * SR)
    j = min(n, i + len(sig))
    if i < n:
        music[i:j] += sig[: j - i]


length = 2 * bar
k = 0
pos = 0.0
while pos < TOTAL + bar:
    chord = CHORDS[k % 4]
    m = int(length * SR * 1.15)
    x = np.arange(m) / SR
    env = np.minimum(1, x / 1.2) * np.exp(-np.maximum(0, x - length) * 3)
    pad = np.zeros(m)
    for note in chord:
        f = hz(note)
        for det in (-0.12, 0.0, 0.12):
            pad += np.sin(2 * np.pi * f * (1 + det / 100) * x + rng.uniform(0, 6)) * 0.05
            pad += np.sin(2 * np.pi * 2 * f * x) * 0.006
    add((pad * env).astype(np.float32), pos)
    # soft plucked arpeggio, eighth notes, Karplus-Strong
    arp = [chord[0] + 12, chord[1] + 12, chord[2] + 12, chord[3] + 12, chord[2] + 12, chord[1] + 12, chord[3] + 12, chord[2] + 12]
    for e in range(16):
        if e % 8 in (5,) and k % 2:
            continue
        f = hz(arp[e % 8] + (12 if e % 4 == 3 else 0))
        period = int(SR / f)
        dur = int(SR * 1.4)
        buf = rng.uniform(-1, 1, period)
        out = np.zeros(dur, np.float32)
        for i in range(dur):
            out[i] = buf[i % period]
            buf[i % period] = 0.497 * (buf[i % period] + buf[(i + 1) % period])
        add(out * 0.07 * np.exp(-np.arange(dur) / SR * 2.2), pos + e * beat / 2)
    # deep bass on the bar
    for b2 in range(2):
        x2 = np.arange(int(bar * SR)) / SR
        bass = np.sin(2 * np.pi * hz(chord[0] - 12) * x2) * np.exp(-x2 * 1.3) * 0.09
        add(bass.astype(np.float32), pos + b2 * bar)
    pos += length
    k += 1

music = sosfilt(butter(2, 5200, "lowpass", fs=SR, output="sos"), music)
music = music / (np.abs(music).max() + 1e-9) * 0.5
# duck the music under the voice
venv = np.sqrt(np.convolve(voice ** 2, np.ones(SR // 10) / (SR // 10), "same"))
duck = np.where(venv > 0.02, 0.32, 1.0)
duck = np.convolve(duck, np.ones(SR // 4) / (SR // 4), "same")
fade = np.clip(tt / 1.5, 0, 1) * np.clip((TOTAL + 0.3 - tt) / 2.5, 0, 1)
mix = voice + music * duck * fade * 0.55
mix = mix[: int((TOTAL + 0.3) * SR)]
mix = mix / (np.abs(mix).max() + 1e-9) * 0.93
st = np.stack([mix, mix], 1)
with wave.open(f"{V}/audio_{CUT}.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
json.dump({"total": round(TOTAL, 3), "scenes": timeline}, open(f"{V}/timeline_{CUT}.json", "w"), indent=1)
print(CUT, "length", round(TOTAL, 1), "s")
