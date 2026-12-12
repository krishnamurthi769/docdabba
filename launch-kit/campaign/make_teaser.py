"""Phase 0 teaser, before anything is announced: a sealed dabba with a "do not open till 2027" tag, and three hints.
Instagram post (1080 x 1350) and story (1080 x 1920). No name, logo or health words. See CREATIVE-BRIEF.md, phase 0.
Writes teaser.html; shoot_teaser.py makes teaser_post.png and teaser_story.png."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

INK, CREAM, KRAFT = "#1f1a17", "#fbf3df", "#e7cf9f"
TEAL, TEAL_L, TERRA, GOLD = "#0e4b45", "#1d6b62", "#b84a27", "#f2ae1c"
SANS = "font-family=\"'Jakarta', 'Segoe UI', Arial, sans-serif\""
HAND = "font-family=\"'Ink Free', 'Segoe Print', cursive\""
DABBA_W, DABBA_H = 1536, 1536          # the photo's pixels; the steel fills x 19-1484, y 0-1520


def dabba(cx, top, size, sid):
    """The sealed dabba with its floor shadow, steam slipping from the lid, and the tag tied to the handle."""
    s = size / DABBA_W
    x = cx - size / 2
    px = lambda u: x + u * s
    py = lambda v: top + v * s
    steam = "".join(f'<path d="M {px(u)} {py(330)} q -26 -50 0 -100 q 26 -50 0 -100" fill="none" stroke="{CREAM}" '
                    f'stroke-width="{7 * s / .4:.1f}" stroke-linecap="round" opacity="{o}" filter="url(#{sid}soft)"/>'
                    for u, o in ((520, .8), (640, .6), (960, .55)))
    knot = (px(1100), py(250))
    tag_x, tag_y = px(1180), py(560)
    tag = (f'<path d="M {knot[0]} {knot[1]} C {knot[0] + 60} {knot[1] + 40}, {tag_x - 40} {tag_y - 90}, {tag_x + 6} {tag_y - 14}" '
           f'fill="none" stroke="{CREAM}" stroke-width="3"/>'
           f'<g transform="translate({tag_x} {tag_y}) rotate(14)">'
           f'<path d="M 0 0 L 34 -46 H 250 Q 262 -46 262 -34 V 106 Q 262 118 250 118 H 34 L 0 72 Z" fill="{INK}" opacity=".35" transform="translate(6 8)"/>'
           f'<path d="M 0 0 L 34 -46 H 250 Q 262 -46 262 -34 V 106 Q 262 118 250 118 H 34 L 0 72 Z" fill="{KRAFT}" stroke="{INK}" stroke-width="2.5"/>'
           f'<circle cx="30" cy="36" r="9" fill="{TEAL}" stroke="{INK}" stroke-width="2"/>'
           f'<text x="150" y="8" text-anchor="middle" {HAND} font-size="34" fill="{INK}">do not open</text>'
           f'<text x="150" y="76" text-anchor="middle" {SANS} font-weight="800" font-size="50" letter-spacing="-1" fill="{TERRA}">till 2027</text>'
           f'</g>')
    return (f'<ellipse cx="{cx}" cy="{py(1515)}" rx="{size * .4:.0f}" ry="{size * .045:.0f}" fill="#000" opacity=".45" filter="url(#{sid}soft)"/>'
            f'<image href="art/dabba_sealed.png" x="{x}" y="{top}" width="{size}" height="{size}"/>' + steam + tag)


def hints(x, y, size, gap):
    rows = [("1", "It&#8217;s not biryani."), ("2", "Your doctor will like it."), ("3", "So will Amma.")]
    out = [f'<text x="{x}" y="{y - size * 1.25:.0f}" {SANS} font-weight="800" font-size="{size * .55:.0f}" letter-spacing="5" fill="{GOLD}">HINTS</text>']
    for i, (n, t) in enumerate(rows):
        cy = y + i * gap
        out.append(f'<circle cx="{x + size * .5}" cy="{cy - size * .33}" r="{size * .5}" fill="{GOLD}"/>'
                   f'<text x="{x + size * .5}" y="{cy - size * .33 + size * .22:.0f}" text-anchor="middle" {SANS} font-weight="800" '
                   f'font-size="{size * .62:.0f}" fill="{INK}">{n}</text>'
                   f'<text x="{x + size * 1.35}" y="{cy}" {SANS} font-weight="700" font-size="{size}" letter-spacing="-.5" fill="{CREAM}">{t}</text>')
    return "".join(out)


def scribble(x, y, text, size, rot=-5):
    return f'<text transform="translate({x} {y}) rotate({rot})" text-anchor="middle" {HAND} font-size="{size}" fill="{GOLD}">{text}</text>'


def poster(sid, h):
    story = h > 1500
    defs = (f'<defs><radialGradient id="{sid}spot" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{TEAL_L}"/>'
            f'<stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>'
            f'<filter id="{sid}soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'
            f'<marker id="{sid}tip" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            f'<path d="M 0 0 L 10 5 L 0 10" fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></marker>'
            f'<filter id="{sid}grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/>'
            f'<feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 .35"/></feComponentTransfer></filter></defs>')
    if story:
        top, hy, size, dx, dy, hint_y, guess = 300, 520, 700, 540, 680, 1500, (540, 1712, "reply with your guess")
        arrow = (f'<path d="M 540 1745 Q 548 1790 540 1830" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round" '
                 f'marker-end="url(#{sid}tip)"/>')
    else:
        top, hy, size, dx, dy, hint_y, guess = 76, 262, 600, 560, 400, 1130, (850, 1190, "guess in the comments")
        arrow = (f'<path d="M 900 1215 Q 960 1260 985 1300" fill="none" stroke="{GOLD}" stroke-width="4" stroke-linecap="round" '
                 f'marker-end="url(#{sid}tip)"/>')
    body = (f'<rect width="1080" height="{h}" fill="{TEAL}"/>'
            f'<circle cx="{dx}" cy="{dy + size * .55:.0f}" r="{size * .78:.0f}" fill="url(#{sid}spot)"/>'
            f'<text x="64" y="{top}" {SANS} font-weight="800" font-size="20" letter-spacing="6" fill="{GOLD}" opacity=".9">#SOMETHINGISCOOKING</text>'
            f'<text x="52" y="{hy}" {SANS} font-weight="800" font-size="{200 if story else 186}" letter-spacing="-8" fill="{GOLD}">Shh.</text>'
            f'<text x="60" y="{hy + (100 if story else 92)}" {SANS} font-weight="800" font-size="{76 if story else 70}" letter-spacing="-2.5" fill="{CREAM}">It&#8217;s still cooking.</text>'
            + dabba(dx, dy, size, sid)
            + hints(66, hint_y, 40 if story else 36, 66 if story else 58)
            + scribble(guess[0], guess[1], guess[2], 46 if story else 40, -4 if story else -6) + arrow
            + f'<rect width="1080" height="{h}" filter="url(#{sid}grain)" opacity=".3" style="mix-blend-mode:multiply"/>')
    return f'<svg id="{sid}" xmlns="http://www.w3.org/2000/svg" width="1080" height="{h}" viewBox="0 0 1080 {h}">{defs}{body}</svg>'


html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Teaser</title>
<style>@font-face {{ font-family: 'Jakarta'; src: url('jakarta-latin.woff2') format('woff2'); font-weight: 200 800; }}
body {{ margin: 0; }} svg {{ display: block; }}</style></head><body>
{poster("post", 1350)}{poster("story", 1920)}
<script>document.fonts.ready.then(() => document.body.dataset.ready = '1');</script></body></html>"""
(HERE / "teaser.html").write_text(html, encoding="utf-8")
print("wrote teaser.html")
