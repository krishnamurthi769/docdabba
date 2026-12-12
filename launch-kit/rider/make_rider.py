"""The delivery poster: a DocDabba rider in the brand T-shirt and helmet, on a bike with the DocDabba box on the back seat.
Flat colours and ink lines, the same style as the home page's kitchen scene. Writes rider.html; shoot_rider.py makes the PNGs."""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

INK = "#2a1d17"
TERRA, TERRA_D, TERRA_L, BLUSH = "#b84a27", "#8f3a1f", "#e07a55", "#f6dccf"
CREAM, PAPER, SAND, SAND_D = "#faf6ee", "#fffaf2", "#efe3d3", "#e2d2bd"
TEAL, TEAL_L, TEAL_D, SAGE, GOLD, GOLD_L = "#0e4b45", "#16615a", "#0a3833", "#3d6b59", "#f2ae1c", "#f6c453"
STEEL, STEEL_D = "#dfe4e6", "#b3bdc2"
SKIN, JEANS, TYRE, ENGINE, ROAD = "#c98e63", "#34465e", "#2b2522", "#4a4440", "#3d3532"
MUTE = "#6b6259"

# The DocDabba logo, copied from frontend/components/Logo.tsx.
HANDLE_AND_TIERS = ("M0 188V84A84 84 0 0 1 168 84V188H154V84A70 70 0 0 0 14 84V188ZM24 94H144V120A16 16 0 0 1 128 136H40A16 16 0 0 1 24 120Z"
                    "M24 146H144V172A16 16 0 0 1 128 188H40A16 16 0 0 1 24 172ZM0 198H168V208A44 44 0 0 1 124 252H44A44 44 0 0 1 0 208Z")
LID = "M24 84A60 60 0 0 1 144 84Z"
WORDMARK = ("M0 -150H40A75.0 75.0 0 0 1 40 0H0ZM21 -129V-21H40A54.0 54.0 0 0 0 40 -129ZM124 -50A51 51 0 1 0 226 -50A51 51 0 1 0 124 -50Z"
            "M145 -50A30 30 0 1 0 205 -50A30 30 0 1 0 145 -50ZM323.900 -84.126A51 51 0 1 0 323.900 -15.874L308.294 -29.926A30 30 0 1 1 308.294 -70.074Z"
            "M340.9 -150H380.9A75.0 75.0 0 0 1 380.9 0H340.9ZM361.9 -129V-21H380.9A54.0 54.0 0 0 0 380.9 -129ZM566.9 0V-100H545.9V-91.243A51 51 0 1 0 545.9 -8.757V0Z"
            "M485.9 -50A30 30 0 1 0 545.9 -50A30 30 0 1 0 485.9 -50ZM587.9 -150H608.9V-91.243A51 51 0 1 1 608.9 -8.757V0H587.9Z"
            "M608.9 -50A30 30 0 1 0 668.9 -50A30 30 0 1 0 608.9 -50ZM704.9 -150H725.9V-91.243A51 51 0 1 1 725.9 -8.757V0H704.9Z"
            "M725.9 -50A30 30 0 1 0 785.9 -50A30 30 0 1 0 725.9 -50ZM917.9 0V-100H896.9V-91.243A51 51 0 1 0 896.9 -8.757V0Z"
            "M836.9 -50A30 30 0 1 0 896.9 -50A30 30 0 1 0 836.9 -50Z")
FONT = "font-family=\"'Jakarta', 'Segoe UI', Arial, sans-serif\""


def P(d, fill="none", sw=3, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def E(cx, cy, rx, ry, fill, sw=3, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>'


def R(x, y, w, h, fill, sw=3, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>'


def tube(pts, fill, w=13):
    """A rounded tube along the points: ink under, colour over (arms, legs, pipes)."""
    d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 6}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def stroke(d, color, w):
    """A coloured line with an ink edge."""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 6}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')


def logo(x, y, height, ink=TEAL):
    """The full DocDabba logo with its top-left corner at (x, y)."""
    s = height / 252
    return (f'<g transform="translate({x} {y}) scale({s:.4f})"><path fill="{ink}" d="{HANDLE_AND_TIERS}"/><path fill="{GOLD}" d="{LID}"/>'
            f'<path fill="{ink}" fill-rule="evenodd" transform="translate(222 198) scale(1.06)" d="{WORDMARK}"/></g>')


def mark(x, y, height, ink=TEAL):
    s = height / 252
    return f'<g transform="translate({x} {y}) scale({s:.4f})"><path fill="{ink}" d="{HANDLE_AND_TIERS}"/><path fill="{GOLD}" d="{LID}"/></g>'


def wordmark(x, base, width, ink):
    s = width / 918.9
    return f'<path fill="{ink}" fill-rule="evenodd" transform="translate({x} {base}) scale({s:.4f})" d="{WORDMARK}"/>'


def wheel(cx, cy, front=False):
    o = [E(cx, cy, 78, 78, TYRE, 3), E(cx, cy, 58, 58, STEEL_D, 2.5), E(cx, cy, 48, 48, ENGINE, 2)]
    if front:
        o.append(E(cx, cy, 30, 30, STEEL_D, 2))
    for k in range(5):
        import math
        a = math.radians(k * 72 + (18 if front else 0))
        o.append(tube([(cx, cy), (round(cx + 46 * math.sin(a), 1), round(cy - 46 * math.cos(a), 1))], STEEL, 8))
    o.append(E(cx, cy, 14, 14, STEEL, 2.5) + E(cx, cy, 4, 4, INK, 0))
    return "".join(o)


def box():
    """The DocDabba delivery box strapped on the back seat."""
    o = [P("M 100 175 L 132 152 L 342 152 L 310 175 Z", GOLD_L, 3),                       # lid, seen from above
         P("M 310 175 L 342 152 L 342 372 L 310 395 Z", TEAL_D, 3),                       # far side
         R(100, 175, 210, 220, TEAL, 3, 4),                                                # front face
         R(100, 175, 210, 24, GOLD, 3, 3),                                                 # lid band
         f'<rect x="110" y="208" width="190" height="178" rx="6" fill="none" stroke="{CREAM}" stroke-opacity=".35" stroke-width="2.5" stroke-dasharray="7 6"/>',
         mark(174, 214, 90, CREAM),
         wordmark(118, 336, 174, CREAM),
         f'<text x="205" y="368" text-anchor="middle" {FONT} font-weight="800" font-size="12.5" letter-spacing="3" fill="{GOLD}">RECOVERY MEALS</text>',
         P("M 150 152 Q 205 132 260 152", sw=5),                                          # handle
         R(96, 395, 236, 10, STEEL_D, 2.5, 3),                                             # rack
         P("M 130 405 L 186 430 M 296 405 L 300 424", sw=5)]
    return "".join(o)


def bike_and_rider():
    """Drawn facing right on a 900 x 600 grid; the tyres touch y = 600."""
    o = []
    # speed lines and dust behind
    for x1, x2, y in ((-70, 60, 222), (-30, 80, 262), (-90, 50, 302), (-50, 70, 342)):
        o.append(f'<path d="M {x1} {y} H {x2}" stroke="{TERRA_L}" stroke-width="7" stroke-linecap="round"/>')
    o.append(E(130, 588, 20, 14, SAND, 2.5) + E(92, 584, 15, 11, SAND, 2.5) + E(62, 591, 10, 8, SAND, 2.5))
    o.append(wheel(240, 520) + wheel(700, 520, front=True))
    # rear mudguard, swing arm, chain cover, silencer
    o.append(stroke("M 166 484 A 84 84 0 0 1 300 446", ENGINE, 10))
    o.append(tube([(240, 520), (392, 500)], ENGINE, 12))
    o.append(P("M 250 506 L 386 488 L 394 512 L 262 530 Z", ENGINE, 3))
    o.append(tube([(440, 506), (300, 470)], STEEL, 10))
    o.append(P("M 148 468 L 302 452 Q 316 464 304 478 L 156 492 Q 136 482 148 468 Z", STEEL, 3) + E(150, 480, 6, 11, STEEL_D, 2.5))
    o.append(box())
    # tail, frame, engine, side panel, seat, tank
    o.append(P("M 170 420 Q 188 396 250 393 L 336 393 L 334 420 L 242 424 Q 206 428 182 440 Z", TERRA, 3) + R(158, 410, 22, 14, "#e0473a", 2.5, 4))
    o.append(tube([(600, 360), (540, 470)], ENGINE, 12))
    o.append(P("M 380 440 L 520 440 L 530 500 Q 520 525 470 528 L 400 525 Q 378 510 380 440 Z", ENGINE, 3))
    o.append("".join(f'<path d="M 394 {y} H 516" stroke="#6b635d" stroke-width="3"/>' for y in (456, 470, 484)) + E(430, 502, 22, 20, STEEL, 2.5))
    o.append(P("M 300 392 L 432 392 L 422 440 L 332 440 Q 306 426 300 392 Z", TERRA, 3))
    o.append(P("M 268 393 Q 270 370 300 366 L 440 362 Q 462 362 466 378 L 460 393 Z", TYRE, 3))
    o.append(P("M 450 386 Q 452 344 500 338 L 580 340 Q 600 346 598 372 L 590 398 Q 520 404 450 400 Z", TERRA, 3))
    o.append(f'<path d="M 470 372 Q 530 364 588 366" stroke="{CREAM}" stroke-width="6" stroke-linecap="round" fill="none"/>')
    # front: fork, mudguard, headlight, handlebar, mirror
    o.append(tube([(640, 330), (700, 520)], STEEL, 16))
    o.append(stroke("M 628 476 A 88 88 0 0 1 772 486", TERRA, 12))
    o.append(P("M 620 290 Q 660 280 672 312 Q 676 345 650 356 L 622 350 Z", TERRA, 3) + E(668, 322, 10, 20, "#fff6d6", 2.5))
    o.append(P("M 618 284 L 602 234", sw=4) + E(600, 224, 15, 10, ENGINE, 2.5))
    o.append(P("M 586 290 L 632 282", sw=9))
    o.append(R(458, 476, 32, 8, ENGINE, 2, 2))
    # rider: neck, shirt, leg, arm, head and helmet
    o.append(P("M 444 240 L 448 210 L 470 210 L 470 240 Z", SKIN, 3))
    o.append(P("M 372 374 Q 364 300 400 250 Q 420 232 448 234 Q 478 240 486 290 Q 490 340 472 374 Z", GOLD, 3))
    o.append(f'<path d="M 440 237 Q 454 248 470 241" stroke="{TEAL}" stroke-width="7" stroke-linecap="round" fill="none"/>')
    o.append(f'<path d="M 376 366 Q 424 374 472 366" stroke="{TEAL}" stroke-width="7" stroke-linecap="round" fill="none"/>')
    o.append(mark(414, 268, 46, TEAL) + wordmark(398, 334, 60, TEAL))
    o.append(P("M 380 352 L 515 350 Q 548 356 540 386 L 520 398 L 385 398 Z", JEANS, 3))
    o.append(tube([(522, 380), (490, 456)], JEANS, 30))
    o.append(P("M 468 452 L 506 450 Q 528 456 524 474 L 468 476 Z", TYRE, 3) + R(466, 472, 60, 7, CREAM, 2, 3))
    o.append(P("M 430 240 Q 472 238 496 270 L 478 293 Q 454 277 432 281 Z", GOLD, 3))
    o.append(f'<path d="M 494 271 L 477 291" stroke="{TEAL}" stroke-width="8" stroke-linecap="round"/>')
    o.append(tube([(486, 284), (530, 306), (590, 292)], SKIN, 16) + E(594, 290, 12, 11, SKIN, 2.5))
    o.append(E(472, 186, 32, 34, SKIN, 3))
    o.append(E(494, 184, 3, 4, INK, 0) + P("M 488 174 Q 494 170 500 173", sw=2.5) + P("M 503 186 Q 510 196 501 199", sw=2.5)
             + P("M 487 206 Q 496 212 503 204", sw=2.5))
    o.append(P("M 432 202 Q 424 150 470 143 Q 516 140 522 182 L 506 182 Q 500 166 480 164 Q 460 167 458 196 L 454 216 Q 438 216 432 202 Z", TEAL, 3))
    o.append(f'<path d="M 440 182 Q 446 154 480 149" stroke="{GOLD}" stroke-width="7" stroke-linecap="round" fill="none"/>')
    o.append(P("M 500 160 Q 530 166 528 190 L 510 188 Q 508 172 494 166 Z", "#5d8c87", 3, 'fill-opacity=".9"'))
    o.append(P("M 458 214 Q 476 224 492 214", sw=2.5))
    # wind past the helmet
    o.append(f'<path d="M 560 150 H 640 M 580 180 H 668" stroke="{TERRA_L}" stroke-width="5" stroke-linecap="round"/>')
    return "".join(o)


def town(ground, w=1080):
    """Low sand-coloured houses, trees and a clinic on the far side of the road."""
    o = []
    houses = [(-10, 130, 150), (130, 100, 210), (240, 150, 120), (400, 120, 170), (530, 170, 140), (700, 110, 200)]
    for x, hw, hh in houses:
        top = ground - hh
        o.append(R(x, top, hw, hh, SAND, 2.5) + R(x - 6, top - 10, hw + 12, 12, SAND_D, 2.5, 2))
        for wx in range(x + 18, x + hw - 30, 42):
            for wy in range(top + 22, ground - 40, 46):
                o.append(R(wx, wy, 20, 24, CREAM, 2, 2))
    # the clinic, with its green cross
    cx = 860
    o.append(R(cx, ground - 220, 120, 220, PAPER, 2.5) + R(cx + 40, ground - 270, 40, 40, PAPER, 2.5, 4)
             + P(f"M {cx + 60} {ground - 262} V {ground - 238} M {cx + 48} {ground - 250} H {cx + 72}", sw=0,
                 extra=f'style="stroke:{SAGE};stroke-width:8"'))
    for x in (100, 370, 830, 1040):
        o.append(R(x - 4, ground - 70, 8, 70, "#8a6a4a", 2) + E(x, ground - 96, 40, 44, SAGE, 2.5) + E(x - 14, ground - 108, 14, 12, "#4f8370", 0))
    return "".join(o)


def headline(x, y1, y2, size, sid):
    swoosh = f'<path id="sw{sid}" d="" fill="none" stroke="{TERRA}" stroke-width="7" stroke-linecap="round"/>'
    return (f'<text x="{x}" y="{y1}" {FONT} font-weight="800" font-size="{size}" letter-spacing="-1.5" fill="{TEAL}">Your recovery meal</text>'
            f'<text id="l2{sid}" x="{x}" y="{y2}" {FONT} font-weight="800" font-size="{size}" letter-spacing="-1.5" fill="{TEAL}">is '
            f'<tspan fill="{TERRA}">on its way.</tspan></text>' + swoosh)


def chip(right, y, text):
    w = 214
    return (R(right - w, y - 30, w, 52, PAPER, 2.5, 26)
            + f'<text x="{right - w / 2}" y="{y + 5}" text-anchor="middle" {FONT} font-weight="800" font-size="24" fill="{TERRA}">{text}</text>')


def band(top, h, w=1080):
    mid = top + h / 2
    return (f'<rect x="0" y="{top}" width="{w}" height="{h}" fill="{TEAL}"/>'
            f'<text x="{w / 2}" y="{mid - 8}" text-anchor="middle" {FONT} font-weight="700" font-size="34" fill="{CREAM}">Food that works beside your doctor&#8217;s advice,</text>'
            f'<text x="{w / 2}" y="{mid + 42}" text-anchor="middle" {FONT} font-weight="800" font-size="34" fill="{GOLD}">not instead of it.</text>')


def poster(h, sid):
    story = h > 1500
    ground = 1520 if story else 1090
    road_top = ground - 40
    o = [f'<svg id="{sid}" xmlns="http://www.w3.org/2000/svg" width="1080" height="{h}" viewBox="0 0 1080 {h}">',
         f'<rect width="1080" height="{h}" fill="{CREAM}"/>']
    # scene
    circle_y = ground - (420 if story else 330)
    o.append(f'<circle cx="560" cy="{circle_y}" r="{440 if story else 360}" fill="{BLUSH}"/>')
    o.append(E(890, circle_y - (250 if story else 190), 62, 62, GOLD, 3))
    for cx, cy, s in ((180, circle_y - 200, 1), (760, circle_y - 300, .8)) if story else ((150, circle_y - 120, .8),):
        o.append(f'<g transform="translate({cx} {cy}) scale({s})">' + P("M -60 20 Q -60 -6 -30 -4 Q -24 -34 6 -30 Q 30 -40 42 -14 Q 70 -14 66 20 Z", PAPER, 2.5) + "</g>")
    # header
    top = 120 if story else 72
    o.append(logo(70, top, 58) + chip(1010, top + 30, "8 AM &#183; 7 PM"))
    hy = 430 if story else 262
    size = 96 if story else 86
    o.append(headline(66, hy, hy + size * 1.12, size, sid))
    o.append(f'<text x="70" y="{hy + size * 1.12 + (90 if story else 78)}" {FONT} font-weight="600" font-size="31" fill="{MUTE}">'
             'Home-cooked. Dietitian-checked. Delivered to your door.</text>')
    o.append(town(road_top))
    o.append(R(-5, road_top, 1090, 140 if story else 130, ROAD, 0) + f'<path d="M 0 {road_top} H 1080" stroke="{INK}" stroke-width="3"/>')
    o.append(f'<path d="M 0 {road_top + 84} H 1080" stroke="{CREAM}" stroke-width="7" stroke-dasharray="60 46" stroke-opacity=".8"/>')
    o.append(f'<ellipse cx="560" cy="{ground + 2}" rx="330" ry="11" fill="#000" fill-opacity=".3"/>')
    o.append(f'<g transform="translate(95 {ground - 600})">{bike_and_rider()}</g>')
    band_top = road_top + (140 if story else 130)
    o.append(band(band_top, h - band_top))
    o.append("</svg>")
    return "".join(o)


SCRIPT = """
document.fonts.ready.then(() => {
  for (const id of ['post', 'story']) {
    const t = document.getElementById('l2' + id), n = t.getNumberOfChars();
    const a = t.getStartPositionOfChar(3), b = t.getEndPositionOfChar(n - 2);
    const y = a.y + 22;
    document.getElementById('sw' + id).setAttribute('d', `M ${a.x + 4} ${y + 4} C ${a.x + 120} ${y - 6}, ${b.x - 140} ${y - 8}, ${b.x + 8} ${y}`);
  }
  document.body.dataset.ready = '1';
});
"""

html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>DocDabba rider poster</title>
<style>
@font-face {{ font-family: 'Jakarta'; src: url('jakarta-latin.woff2') format('woff2'); font-weight: 200 800; }}
body {{ margin: 0; background: #ddd; }} svg {{ display: block; margin: 0 0 40px; }}
</style></head><body>
{poster(1350, 'post')}
{poster(1920, 'story')}
<script>{SCRIPT}</script>
</body></html>"""

(HERE / "rider.html").write_text(html, encoding="utf-8")
print("wrote", HERE / "rider.html")
