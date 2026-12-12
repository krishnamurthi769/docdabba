"""Turn the founder's 12 phone clips into the finished "The Plate" reel (1080x1920, ~22 s).

Put clips in clips/ as 01.mp4 ... 12.mp4 (.mov/.3gp also fine). Optional starts.json: {"04": 2.3}
(where in each clip the action starts, in seconds; default 1.0). Missing clips become a "shoot this" card.

    C:\\Python311\\python.exe make_reel.py
"""
import glob, html, json, os, re, subprocess, sys

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
FF = imageio_ffmpeg.get_ffmpeg_exe()
TMP = os.path.join(HERE, "_build")
OUT = os.path.join(HERE, "the_plate_reel.mp4")
SHOTS = json.load(open(os.path.join(HERE, "shots.json"), encoding="utf-8"))
STARTS = {}
if os.path.exists(os.path.join(HERE, "starts.json")):
    STARTS = json.load(open(os.path.join(HERE, "starts.json"), encoding="utf-8"))
os.makedirs(TMP, exist_ok=True)
sys.stdout.reconfigure(encoding="utf-8")

CSS = """
@font-face{font-family:J;src:url(jakarta-latin.woff2)}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:J,sans-serif;overflow:hidden}
.top{position:absolute;left:60px;right:60px;top:230px;text-align:center;color:#fff;font-weight:800;font-size:68px;line-height:1.13;
 paint-order:stroke fill;-webkit-text-stroke:13px #1f1a17;letter-spacing:-.5px}
.sub{position:absolute;left:70px;right:70px;top:1330px;text-align:center}
.end .sub{top:930px}
.k{display:inline-block;background:rgba(20,16,14,.8);color:#fff;font-weight:700;font-size:42px;padding:14px 28px;border-radius:18px;line-height:1.25}
.e{display:block;margin-top:10px;color:#fbf3df;font-size:30px;font-weight:600;text-shadow:0 2px 8px #000,0 0 3px #000}
.band{position:absolute;left:0;right:0;top:1230px;bottom:0;background:#0e4b45;padding:64px 70px;color:#fbf3df}
.band img{height:92px}
.band .l1{font-size:54px;font-weight:800;margin-top:34px;line-height:1.15}
.band .l2{display:inline-block;margin-top:26px;background:#f2ae1c;color:#1f1a17;font-weight:800;font-size:42px;padding:14px 26px;border-radius:14px}
.miss{position:absolute;left:90px;right:90px;top:640px;background:#fbf3df;border:6px dashed #b84a27;border-radius:28px;padding:50px;color:#1f1a17}
.miss b{display:block;font-size:64px;color:#b84a27}
.miss p{font-size:38px;margin-top:20px;line-height:1.3;font-weight:600}
"""


def overlay_html(s, missing):
    parts = []
    if s.get("top"):
        parts.append(f'<div class="top">{s["top"]}</div>')
    if s.get("kn"):
        en = f'<span class="e">{s["en"]}</span>' if s.get("en") else ""
        parts.append(f'<div class="sub"><span class="k">{s["kn"]}</span>{en}</div>')
    if s.get("end"):
        parts.append('<div class="band"><img src="logo-rev.svg"><div class="l1">Starting in Yadgir.<br>Only 20 founding families.</div>'
                     '<div class="l2">Link in bio</div></div>')
    if missing:
        parts.append(f'<div class="miss"><b>Shoot clip {s["n"]}</b><p>{html.escape(s["shoot"])}</p><p>Sound: {html.escape(s["sound"])}</p></div>')
    cls = "end" if s.get("end") else ""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{cls}">{"".join(parts)}</body></html>'


def probe(path):
    err = subprocess.run([FF, "-hide_banner", "-i", path], capture_output=True, text=True, errors="ignore").stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0
    return dur, "Audio:" in err


def find_clip(n):
    for p in sorted(glob.glob(os.path.join(HERE, "clips", f"{n}.*"))):
        return p
    return None


# 1. text overlays, rendered in the brand font with a transparent background
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for s in SHOTS:
        s["clip"] = find_clip(s["n"])
        path = os.path.join(HERE, f"_ov_{s['n']}.html")
        open(path, "w", encoding="utf-8").write(overlay_html(s, s["clip"] is None))
        pg.goto("file:///" + path.replace("\\", "/"))
        pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
        pg.screenshot(path=os.path.join(TMP, f"ov_{s['n']}.png"), omit_background=True)
        os.remove(path)
    b.close()

# 2. one segment per shot, all with identical encoding so they join without re-encoding
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
LOOK = {"dull": ",eq=saturation=0.35", "dark": ",eq=saturation=0.25:brightness=-0.16"}
segs, missing = [], []
for s in SHOTS:
    d, ov = s["dur"], os.path.join(TMP, f"ov_{s['n']}.png")
    seg = os.path.join(TMP, f"seg_{s['n']}.mp4")
    look = LOOK.get(s.get("look"), "")
    if s["clip"]:
        cdur, has_a = probe(s["clip"])
        st = float(STARTS.get(s["n"], 1.0))
        st = max(0.0, min(st, max(0.0, cdur - d)))
        ins = ["-ss", f"{st:.2f}", "-i", s["clip"], "-loop", "1", "-i", ov]
        if not has_a:
            ins += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        a_in = "0:a" if has_a else "2:a"
        vf = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,"
              f"tpad=stop_mode=clone:stop_duration=10,trim=duration={d},setpts=PTS-STARTPTS{look}[b];"
              f"[b][1:v]overlay=0:0:shortest=1[v];"
              f"[{a_in}]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={d},asetpts=PTS-STARTPTS[a]")
    else:
        missing.append(s["n"])
        ins = ["-f", "lavfi", "-i", f"color=c=0x6f4429:s=1080x1920:r=30:d={d}", "-loop", "1", "-i", ov,
               "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        vf = (f"[0:v]setsar=1[b];[b][1:v]overlay=0:0:shortest=1[v];"
              f"[2:a]atrim=duration={d},asetpts=PTS-STARTPTS[a]")
    cmd = [FF, "-y", "-loglevel", "error", *ins, "-filter_complex", vf, "-map", "[v]", "-map", "[a]", "-t", str(d), *ENC, seg]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    if r.returncode:
        sys.exit(f"Clip {s['n']} failed:\n{r.stderr[-1500:]}")
    segs.append(seg)
    print(f"clip {s['n']}: {'ok' if s['clip'] else 'MISSING (placeholder card)'}")

# 3. join
lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join(f"file '{x.replace(chr(92), '/')}'\n" for x in segs))
subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                "-movflags", "+faststart", OUT], check=True)
print("\nwrote", OUT)
if missing:
    print("still to shoot:", ", ".join(missing))
