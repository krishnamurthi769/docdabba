"""The story poster: an AI-drawn editorial illustration (no text) with the words set on top in the site's font.
Problem (the storm after discharge) -> the turn (dietitian checks, home kitchen cooks) -> relief (at the door, twice a day).
No brand name or logo until the launch. Writes story.html; shoot_story_poster.py makes story_poster.png (1080 x 1920)."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ART = "https://ai-thumbnails.s3.amazonaws.com/editor/df18df5d-b5df-4195-9b43-c1bb718cf74a/799810cd-3be5-47f7-b197-d2ef500a74d1.jpeg"

INK, CREAM, TEAL, TERRA = "#1f1a17", "#fbf3df", "#0e4b45", "#b84a27"
FONT = "font-family=\"'Jakarta', 'Segoe UI', Arial, sans-serif\""


def tag(cx, cy, n, text, w, rot=0):
    """A cream label with a teal number, sitting on the art like a paper tag."""
    x = cx - w / 2
    return (f'<g transform="rotate({rot} {cx} {cy})">'
            f'<rect x="{x}" y="{cy - 30}" width="{w}" height="60" rx="30" fill="{CREAM}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{x + 30}" cy="{cy}" r="21" fill="{TEAL}"/>'
            f'<text x="{x + 30}" y="{cy + 8}" text-anchor="middle" {FONT} font-weight="800" font-size="22" fill="{CREAM}">{n}</text>'
            f'<text x="{x + 62}" y="{cy + 9}" {FONT} font-weight="700" font-size="26" fill="{INK}">{text}</text></g>')


svg = f"""<svg id="poster" xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
<image href="{ART}" x="0" y="0" width="1080" height="1920" preserveAspectRatio="xMidYMid slice"/>
<text x="64" y="74" {FONT} font-weight="800" font-size="20" letter-spacing="5" fill="{TERRA}">SOMETHING IS COOKING &#183; 2027</text>
<text x="60" y="150" {FONT} font-weight="800" font-size="70" letter-spacing="-1.5" fill="{INK}">Discharged. Now what?</text>
{tag(540, 236, 1, "&#8220;Eat light,&#8221; says the doctor. But what?", 560, -1.5)}
{tag(540, 1214, 2, "A dietitian checks it. A home kitchen cooks it.", 652, 1)}
{tag(790, 1872, 3, "At your door, 8 AM &amp; 7 PM.", 410, -1.5)}
</svg>"""

html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Story poster</title>
<style>@font-face {{ font-family: 'Jakarta'; src: url('jakarta-latin.woff2') format('woff2'); font-weight: 200 800; }}
body {{ margin: 0; }} svg {{ display: block; }}</style></head>
<body>{svg}<script>document.fonts.ready.then(() => document.body.dataset.ready = '1');</script></body></html>"""

(HERE / "story.html").write_text(html, encoding="utf-8")
print("wrote story.html")
