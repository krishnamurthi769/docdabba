"""Subtitle files (.srt) and a script sheet for each cut, from the same timeline the video uses."""
import json, os, re

V = os.path.dirname(os.path.abspath(__file__))


def stamp(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


for cut, per_line in (("film", 9), ("short", 6)):
    tl = json.load(open(f"{V}/timeline_{cut}.json"))
    n, srt, sheet = 1, [], [f"DocDabba {cut}: {tl['total']:.0f} seconds", ""]
    for s in tl["scenes"]:
        sheet.append(f"[{s['start']:5.1f}s] {s['id'].upper()}  ({s['kind']}{', ' + s.get('shot', '') if s.get('shot') else ''})")
        sheet.append(f"   Voice: {s['line']}")
        if s.get("caption") or s.get("title"):
            sheet.append(f"   On screen: {s.get('caption') or s.get('title')}")
        sheet.append("")
        parts = []
        for p in re.split(r"(?<=[,.:?])\s+", s["line"].replace("A.I.", "AI")):
            w = p.split()
            parts += [" ".join(w[i:i + per_line]) for i in range(0, len(w), per_line)]
        total = sum(len(p) for p in parts)
        t = s["voice_start"]
        for p in parts:
            d = s["voice_dur"] * len(p) / total
            srt += [str(n), f"{stamp(t)} --> {stamp(t + d)}", p, ""]
            n += 1
            t += d
    os.makedirs(f"{V}/out", exist_ok=True)
    open(f"{V}/out/docdabba_{cut}.srt", "w", encoding="utf-8").write("\n".join(srt))
    open(f"{V}/out/docdabba_{cut}_script.txt", "w", encoding="utf-8").write("\n".join(sheet))
    print(cut, n - 1, "subtitles")
