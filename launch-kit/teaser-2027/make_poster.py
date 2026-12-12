"""2027 teaser: her kitchen -> her ride -> your table, joined by one line of kolam dots.
Run this to write poster.html, then shoot it with Playwright (post 1080x1350, #story 1080x1920)."""
import math
import pathlib

INK, MAROON, SINDOOR, MARIGOLD, HALDI, TEAL, LEAF, CREAM = "#2a1a14", "#7a1f2b", "#d6342c", "#f08a24", "#f2b417", "#0f6f6a", "#3f7d3a", "#fdf3df"
STEEL, STEEL_D = "#c9ced3", "#8f979e"


def arm(points, skin, sleeve, w=16):
    pts = " ".join(f"{x},{y}" for x, y in points)
    (sx, sy), (bx, by), (hx, hy) = points[0], points[-2], points[-1]
    wx, wy = bx + (hx - bx) * .72, by + (hy - by) * .72
    return (f'<polyline points="{pts}" stroke="{skin}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{sx}" cy="{sy}" r="{w}" fill="{sleeve}"/>'
            f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="{w * .6:.1f}" fill="none" stroke="{SINDOOR}" stroke-width="3"/>'
            f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="{w * .76:.1f}" fill="none" stroke="{HALDI}" stroke-width="2.5"/>'
            f'<circle cx="{hx}" cy="{hy}" r="{w * .62:.1f}" fill="{skin}"/>')


def mother(x, y, s, skin, saree, border, blouse, arms, after=""):
    """A mother in a saree, feet at (x, y), drawn 420 units tall then scaled by s."""
    gajra = "".join(f'<circle cx="{26 + 17 * math.cos(a):.1f}" cy="{-404 + 17 * math.sin(a):.1f}" r="4" fill="#fff" stroke="#e8dcc0" stroke-width="1"/>'
                    for a in [math.radians(d) for d in range(-150, 31, 30)])
    return f'''<g transform="translate({x} {y}) scale({s})">
  <path d="M-44 -320 Q -50 -260 -36 -200 Q -58 -100 -64 -8 L 64 -8 Q 58 -100 36 -200 Q 50 -260 44 -320 Q 0 -334 -44 -320 Z" fill="{saree}"/>
  <path d="M44 -322 Q 20 -262 -36 -200 L -16 -192 Q 40 -250 58 -316 Z" fill="{saree}" stroke="{border}" stroke-width="6" stroke-linejoin="round"/>
  <rect x="-9" y="-352" width="18" height="32" fill="{skin}"/>
  <path d="M-12 -326 Q 0 -300 12 -326" stroke="{INK}" stroke-width="2.5" fill="none" stroke-dasharray="1 4"/><circle cx="0" cy="-305" r="4" fill="{HALDI}"/>
  <circle cx="26" cy="-404" r="17" fill="{INK}"/>{gajra}
  <ellipse cx="0" cy="-382" rx="30" ry="36" fill="{skin}"/>
  <path d="M-32 -376 Q -36 -424 0 -422 Q 36 -424 32 -376 Q 28 -402 2 -404 Q -26 -402 -32 -376 Z" fill="{INK}"/>
  <line x1="1" y1="-420" x2="1" y2="-405" stroke="{SINDOOR}" stroke-width="3.5" stroke-linecap="round"/><circle cx="0" cy="-391" r="4.5" fill="{SINDOOR}"/>
  <g stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"><path d="M-17 -381 q 6 5 12 0"/><path d="M5 -381 q 6 5 12 0"/><path d="M-9 -363 q 9 7 18 0"/></g>
  <circle cx="7" cy="-371" r="3.2" fill="none" stroke="{HALDI}" stroke-width="2"/>
  <circle cx="-31" cy="-370" r="4.5" fill="{HALDI}"/><circle cx="31" cy="-370" r="4.5" fill="{HALDI}"/>
  {arms}{after}
</g>'''


def arch(x0, x1, top, bottom, fill):
    r = (x1 - x0) / 2
    return (f'<path d="M{x0} {bottom} V {top + r} A {r} {r} 0 0 1 {x1} {top + r} V {bottom} Z" fill="{fill}"/>'
            f'<path d="M{x0 + 10} {bottom} V {top + r} A {r - 10} {r - 10} 0 0 1 {x1 - 10} {top + r} V {bottom}" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/>')


def clip(name, x0, x1, top, bottom):
    r = (x1 - x0) / 2
    return f'<clipPath id="{name}"><path d="M{x0} {bottom} V {top + r} A {r} {r} 0 0 1 {x1} {top + r} V {bottom} Z"/></clipPath>'


def badge(x, y, n):
    return (f'<circle cx="{x}" cy="{y}" r="25" fill="{MAROON}" stroke="{CREAM}" stroke-width="5"/>'
            f'<text x="{x}" y="{y + 9}" fill="#fff" font-family="Georgia, serif" font-weight="700" font-size="26" text-anchor="middle">{n}</text>')


def heart(x, y, s, c=SINDOOR):
    return f'<path transform="translate({x} {y}) scale({s})" d="M0 12 C -22 -2, -14 -24, 0 -12 C 14 -24, 22 -2, 0 12 Z" fill="{c}"/>'


def steam(x, y, h=40):
    return (f'<g stroke="#a59780" stroke-width="3.5" fill="none" stroke-linecap="round" stroke-dasharray="1 8">'
            f'<path d="M{x - 10} {y} c -9 -{h * .35:.0f} 9 -{h * .6:.0f} 0 -{h}"/><path d="M{x + 10} {y} c 9 -{h * .35:.0f} -9 -{h * .6:.0f} 0 -{h}"/></g>')


def label(x, y, word, roman, meaning, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="Nirmala UI, sans-serif" font-weight="700" font-size="58" fill="{MAROON}" text-anchor="{anchor}">{word}</text>'
            f'<text x="{x}" y="{y + 36}" font-family="Georgia, serif" font-style="italic" font-size="23" fill="{TEAL}" text-anchor="{anchor}">{roman} · {meaning}</text>')


# ---- 1. her kitchen ------------------------------------------------------------------------------
kitchen_bg = arch(40, 420, 14, 330, "#fde3a7")
kitchen = f'''
  <line x1="92" y1="134" x2="368" y2="134" stroke="#9b6230" stroke-width="7" stroke-linecap="round"/>
  <rect x="98" y="98" width="30" height="36" rx="5" fill="{STEEL}" stroke="{STEEL_D}" stroke-width="2"/><rect x="95" y="94" width="36" height="7" rx="3" fill="{STEEL_D}"/>
  <rect x="246" y="104" width="22" height="30" rx="4" fill="{HALDI}"/><rect x="274" y="98" width="22" height="36" rx="4" fill="{SINDOOR}"/><rect x="302" y="106" width="22" height="28" rx="4" fill="#7a4a2e"/>
  <ellipse cx="346" cy="126" rx="20" ry="8" fill="{STEEL}" stroke="{STEEL_D}" stroke-width="2"/><rect x="326" y="112" width="40" height="14" fill="{STEEL}"/><ellipse cx="346" cy="112" rx="20" ry="7" fill="#dfe3e6" stroke="{STEEL_D}" stroke-width="2"/>
  <g stroke="#7a4a2e" stroke-width="4" stroke-linecap="round"><line x1="388" y1="150" x2="388" y2="196"/><line x1="374" y1="150" x2="374" y2="184"/></g>
  <circle cx="388" cy="200" r="7" fill="#7a4a2e"/><ellipse cx="374" cy="188" rx="6" ry="4" fill="#7a4a2e"/>
'''
cook = mother(168, 352, .56, "#9a5f3c", TEAL, HALDI, MAROON,
              arm([(-44, -318), (-62, -250), (-24, -200)], "#9a5f3c", MAROON) + arm([(44, -318), (98, -268), (146, -236)], "#9a5f3c", MAROON))
kitchen += cook + f'''
  <rect x="52" y="268" width="356" height="62" fill="#b5753a"/><rect x="48" y="262" width="364" height="10" rx="3" fill="#d6995a"/>
  <g stroke="#93592a" stroke-width="3"><line x1="170" y1="276" x2="170" y2="330"/><line x1="290" y1="276" x2="290" y2="330"/></g>
  <circle cx="158" cy="302" r="4" fill="#93592a"/><circle cx="182" cy="302" r="4" fill="#93592a"/>
  <rect x="246" y="250" width="132" height="12" rx="4" fill="#4a4a4a"/>
  <path d="M296 250 q 4 -10 8 0 M 314 250 q 4 -10 8 0" fill="#3b7bd6"/>
  <path d="M256 236 Q 312 280 368 236 Z" fill="#3a3a3a"/><ellipse cx="312" cy="236" rx="56" ry="7" fill="#e0a030"/>
  <path d="M252 236 q -8 -4 -4 -10 M 372 236 q 8 -4 4 -10" stroke="#3a3a3a" stroke-width="4" fill="none"/>
  <line x1="250" y1="219" x2="318" y2="236" stroke="{STEEL_D}" stroke-width="5" stroke-linecap="round"/>
  {steam(318, 222, 38)}{heart(320, 164, 1.25)}
'''

# ---- 2. on her way -------------------------------------------------------------------------------
homes = "".join(f'<rect x="{a}" y="{548 - h}" width="{b - a}" height="{h}" fill="{c}" opacity=".6"/><path d="M{(a + b) / 2 - 9} 548 v-22 a9 9 0 0 1 18 0 v22 Z" fill="{d}" opacity=".8"/>'
                for a, b, h, c, d in [(596, 660, 86, "#ef9aa6", TEAL), (662, 732, 122, HALDI, MAROON), (734, 800, 76, "#fff6e6", SINDOOR), (802, 872, 112, "#3d9a92", HALDI), (874, 944, 94, "#7d9bdc", MAROON)])
ride_bg = arch(580, 960, 274, 590, "#cfe7e1")
ride = homes + f'''
  <rect x="580" y="546" width="380" height="44" fill="#e7d9bf"/><line x1="592" y1="570" x2="950" y2="570" stroke="#fff" stroke-width="4" stroke-dasharray="18 14"/>
  <g stroke="#8d8677" stroke-width="4" stroke-linecap="round"><line x1="598" y1="478" x2="630" y2="478"/><line x1="592" y1="504" x2="636" y2="504"/><line x1="604" y1="530" x2="632" y2="530"/></g>
  <g>
    <rect x="644" y="432" width="46" height="22" rx="5" fill="{STEEL}" stroke="{STEEL_D}" stroke-width="2"/>
    <rect x="644" y="454" width="46" height="22" rx="5" fill="{STEEL}" stroke="{STEEL_D}" stroke-width="2"/>
    <rect x="644" y="476" width="46" height="22" rx="5" fill="{STEEL}" stroke="{STEEL_D}" stroke-width="2"/>
    <path d="M652 432 V 416 H 682 V 432" stroke="{STEEL_D}" stroke-width="4" fill="none"/>
    <g fill="{SINDOOR}"><rect x="644" y="441" width="46" height="4"/><rect x="644" y="463" width="46" height="4"/><rect x="644" y="485" width="46" height="4"/></g>
  </g>
  <circle cx="690" cy="556" r="25" fill="#2f2f2f"/><circle cx="690" cy="556" r="9" fill="{STEEL}"/>
  <circle cx="862" cy="556" r="25" fill="#2f2f2f"/><circle cx="862" cy="556" r="9" fill="{STEEL}"/>
  <path d="M654 548 Q 650 506 700 500 L 774 500 Q 782 530 792 540 L 762 552 Z" fill="{HALDI}"/>
  <rect x="770" y="536" width="66" height="10" rx="3" fill="#3a2a22"/>
  <path d="M828 548 L 842 470 L 864 470 L 874 548 Z" fill="{HALDI}"/><path d="M838 538 Q 862 520 886 540" stroke="{HALDI}" stroke-width="9" fill="none"/>
  <line x1="853" y1="470" x2="849" y2="442" stroke="#3a2a22" stroke-width="5"/><line x1="836" y1="442" x2="868" y2="438" stroke="#3a2a22" stroke-width="5" stroke-linecap="round"/>
  <circle cx="868" cy="458" r="7" fill="#fff"/>
  <path d="M688 500 Q 692 486 722 486 L 772 488 Q 778 494 772 500 Z" fill="#3a2a22"/>
  <!-- rider in a saree, helmet on -->
  <path d="M748 430 Q 712 430 690 458 Q 716 448 748 454 Z" fill="#a82424"/><path d="M690 458 Q 716 448 748 454" stroke="{HALDI}" stroke-width="3" fill="none"/>
  <path d="M730 494 L 742 428 Q 760 414 778 428 L 772 494 Z" fill="{SINDOOR}"/>
  <path d="M732 478 L 806 482 Q 815 494 806 503 L 736 503 Z" fill="{SINDOOR}"/>
  <path d="M794 490 L 818 490 L 824 540 L 800 540 Z" fill="{SINDOOR}"/><path d="M800 532 L 824 532 L 824 540 L 800 540 Z" fill="{HALDI}"/>
  <ellipse cx="816" cy="543" rx="12" ry="5" fill="#8a5536"/>
  <rect x="756" y="398" width="11" height="20" fill="#8a5536"/>
  <circle cx="765" cy="394" r="20" fill="#8a5536"/>
  <path d="M741 398 Q 740 362 768 362 Q 794 364 790 390 L 774 386 Q 760 384 754 400 Z" fill="{MARIGOLD}"/>
  <path d="M752 372 Q 768 364 784 372" stroke="#fff" stroke-width="4" fill="none"/>
  <path d="M754 400 Q 760 414 776 408" stroke="#3a2a22" stroke-width="2.5" fill="none"/>
  <circle cx="776" cy="392" r="2.6" fill="{INK}"/><path d="M772 402 q 5 4 10 0" stroke="{INK}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  <circle cx="782" cy="387" r="2.8" fill="{SINDOOR}"/><circle cx="761" cy="407" r="3.5" fill="{HALDI}"/>
  {arm([(764, 428), (802, 448), (842, 442)], "#8a5536", HALDI, w=10)}
'''

# ---- 3. at your table ----------------------------------------------------------------------------
toran = "".join(f'<circle cx="{x}" cy="{612 + 10 * math.sin((x - 90) / 280 * math.pi):.1f}" r="7" fill="{MARIGOLD if i % 2 else HALDI}"/>' for i, x in enumerate(range(96, 372, 15)))
leaves = "".join(f'<path d="M{x} {618 + 10 * math.sin((x - 90) / 280 * math.pi):.1f} q -6 12 0 22 q 6 -10 0 -22 z" fill="{LEAF}"/>' for x in range(111, 372, 45))


def leaf(cx, cy, w):
    return (f'<path d="M{cx - w} {cy} Q {cx} {cy - 22} {cx + w} {cy - 4} Q {cx} {cy + 16} {cx - w} {cy} Z" fill="#4c9a3a"/>'
            f'<path d="M{cx - w + 6} {cy} Q {cx} {cy - 8} {cx + w - 6} {cy - 4}" stroke="#7cc06a" stroke-width="2" fill="none"/>'
            f'<ellipse cx="{cx - w * .3}" cy="{cy - 6}" rx="{w * .26}" ry="7" fill="#fffaf0"/><circle cx="{cx + w * .12}" cy="{cy - 6}" r="6" fill="{HALDI}"/>'
            f'<circle cx="{cx + w * .42}" cy="{cy - 6}" r="5" fill="{LEAF}"/><circle cx="{cx + w * .26}" cy="{cy + 3}" r="4" fill="{MARIGOLD}"/>')


table_bg = arch(40, 420, 544, 872, "#f9d5cf")
table = toran + leaves + f'''
  <rect x="62" y="826" width="336" height="44" rx="4" fill="#e9c88f"/>
  <g stroke="#d4ab68" stroke-width="3">{"".join(f'<line x1="{x}" y1="828" x2="{x}" y2="868"/>' for x in range(78, 396, 16))}</g>
  <!-- grandfather -->
  <ellipse cx="140" cy="826" rx="64" ry="20" fill="#f3efe6" stroke="#d8d1c2" stroke-width="2"/>
  <path d="M110 828 L 116 752 Q 140 740 164 752 L 170 828 Z" fill="#fbf8f1" stroke="#d8d1c2" stroke-width="2"/>
  <g stroke="#d8d1c2" stroke-width="2"><line x1="140" y1="752" x2="140" y2="790"/></g><circle cx="140" cy="768" r="2.5" fill="#d8d1c2"/><circle cx="140" cy="780" r="2.5" fill="#d8d1c2"/>
  <rect x="133" y="732" width="14" height="16" fill="#7d4a2e"/>
  <circle cx="140" cy="716" r="24" fill="#7d4a2e"/>
  <path d="M116 716 Q 114 696 124 694 M 164 716 Q 166 696 156 694" stroke="#e7e3dc" stroke-width="7" fill="none" stroke-linecap="round"/>
  <g stroke="{INK}" stroke-width="2.5" fill="none"><circle cx="131" cy="714" r="7.5"/><circle cx="150" cy="714" r="7.5"/><line x1="138" y1="713" x2="143" y2="713"/></g>
  <path d="M128 728 Q 140 722 152 728 Q 140 733 128 728 Z" fill="#f3f1ec"/>
  <path d="M132 735 q 8 6 16 0" stroke="{INK}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  {arm([(116, 758), (100, 796), (122, 816)], "#7d4a2e", "#fbf8f1", w=10)}
  {arm([(164, 758), (182, 784), (156, 738)], "#7d4a2e", "#fbf8f1", w=10)}
  <!-- granddaughter -->
  <ellipse cx="306" cy="832" rx="48" ry="16" fill="#c2185b"/><path d="M260 836 Q 306 846 352 836" stroke="{HALDI}" stroke-width="5" fill="none"/>
  <path d="M288 834 L 292 782 Q 306 774 320 782 L 324 834 Z" fill="#c2185b"/><path d="M292 790 L 320 790" stroke="{HALDI}" stroke-width="4"/>
  <circle cx="306" cy="756" r="21" fill="#a86d45"/>
  <path d="M285 754 Q 284 730 306 731 Q 328 730 327 754 Q 320 742 306 742 Q 292 742 285 754 Z" fill="{INK}"/>
  <path d="M286 752 q -12 10 -8 30 M 326 752 q 12 10 8 30" stroke="{INK}" stroke-width="7" fill="none" stroke-linecap="round"/>
  <circle cx="279" cy="772" r="4" fill="{SINDOOR}"/><circle cx="333" cy="772" r="4" fill="{SINDOOR}"/>
  <circle cx="306" cy="747" r="3" fill="{SINDOOR}"/>
  <g stroke="{INK}" stroke-width="2.5" fill="none" stroke-linecap="round"><path d="M295 755 q 4 -4 8 0"/><path d="M309 755 q 4 -4 8 0"/></g>
  <path d="M297 764 Q 306 774 315 764 Z" fill="{INK}"/>
  {arm([(290, 788), (276, 808), (292, 822)], "#a86d45", "#c2185b", w=9)}
  {arm([(322, 788), (344, 778), (346, 756)], "#a86d45", "#c2185b", w=9)}
  <path d="M342 752 v -10" stroke="#a86d45" stroke-width="6" stroke-linecap="round"/>
  <!-- the opened tiffin -->
  <ellipse cx="222" cy="842" rx="26" ry="9" fill="{STEEL}" stroke="{STEEL_D}" stroke-width="2"/>
  <rect x="196" y="818" width="52" height="24" fill="{STEEL}"/><ellipse cx="222" cy="818" rx="26" ry="9" fill="#e8b23c" stroke="{STEEL_D}" stroke-width="2"/>
  <ellipse cx="252" cy="860" rx="20" ry="7" fill="{STEEL}" stroke="{STEEL_D}" stroke-width="2"/><ellipse cx="252" cy="856" rx="16" ry="5" fill="#fffaf0"/>
  {steam(222, 806, 34)}{heart(222, 756, 1)}
  {leaf(132, 860, 46)}{leaf(312, 862, 38)}
'''

# ---- the dots that join them ---------------------------------------------------------------------
route = "M330 156 C 460 120, 560 210, 600 300 S 660 380, 666 410 M666 510 C 650 640, 420 560, 300 640 S 222 700, 222 790"
dots = (f'<path d="{route}" stroke="#fff" stroke-width="16" fill="none" stroke-linecap="round" stroke-dasharray="0 22"/>'
        f'<path d="{route}" stroke="{SINDOOR}" stroke-width="9" fill="none" stroke-linecap="round" stroke-dasharray="0 22"/>')

seal_text = "MORE CLUES SOON  ✦  COMING 2027  ✦  "
seal = f'''<g transform="translate(856 770)">
  <circle r="96" fill="{MAROON}"/><circle r="84" fill="none" stroke="{HALDI}" stroke-width="2" stroke-dasharray="2 6"/>
  <path id="ring" d="M -66 0 A 66 66 0 1 1 66 0 A 66 66 0 1 1 -66 0" fill="none"/>
  <text font-family="Segoe UI, sans-serif" font-weight="700" font-size="15" letter-spacing="2.2" fill="#fff"><textPath href="#ring">{seal_text}</textPath></text>
  <circle r="48" fill="{CREAM}"/>
  <text y="10" text-anchor="middle" font-family="Georgia, serif" font-weight="700" font-size="31" fill="{MAROON}">2027</text>
  {heart(0, -28, .5)}
</g>'''

labels = (label(470, 112, "ಅಡುಗೆ", "aḍuge", "in her kitchen") + badge(230, 14, 1)
          + label(556, 430, "பயணம்", "payaṇam", "on her way", "end") + badge(770, 274, 2)
          + label(462, 708, "విందు", "vindu", "at your table") + badge(230, 544, 3))

scene = f'''<svg class="scene" viewBox="0 -14 1000 900" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>{clip("ck", 40, 420, 14, 330)}{clip("cr", 580, 960, 274, 590)}{clip("ct", 40, 420, 544, 872)}</defs>
  {kitchen_bg}{ride_bg}{table_bg}{dots}
  <g clip-path="url(#ck)">{kitchen}</g><g clip-path="url(#cr)">{ride}</g><g clip-path="url(#ct)">{table}</g>
  {labels}{seal}
</svg>'''

# ---- marigold toran across the top ---------------------------------------------------------------
flowers, tleaves = [], []
for i in range(35):
    t = i / 34
    x = (1 - t) ** 2 * 44 + 2 * (1 - t) * t * 540 + t ** 2 * 1036
    y = (1 - t) ** 2 * 34 + 2 * (1 - t) * t * 104 + t ** 2 * 34
    flowers.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{MARIGOLD if i % 2 else HALDI}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="none" stroke="#c96a12" stroke-width="2" stroke-dasharray="3 4"/>')
    if i % 3 == 1:
        tleaves.append(f'<path d="M{x:.1f} {y + 6:.1f} q -9 20 0 36 q 9 -16 0 -36 z" fill="{LEAF}"/>')
top = f'<svg class="toran" viewBox="0 0 1080 120" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M44 34 Q 540 104 1036 34" stroke="#8a5a2b" stroke-width="3" fill="none"/>{"".join(tleaves)}{"".join(flowers)}</svg>'

ribbon = ' <i></i> '.join(['ಅಮ್ಮನ ಕೈರುಚಿ', 'माँ के हाथ का स्वाद', 'அம்மா கை மணம்', 'అమ్మ చేతి వంట'])

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>2027 teaser</title>
<style>
  * {{ box-sizing: border-box; margin: 0; }}
  html, body {{ background: {CREAM}; }}
  .poster {{ width: 1080px; height: 1350px; position: relative; overflow: hidden; color: {INK};
    background: radial-gradient(ellipse at 50% 45%, #fff9ec 0%, {CREAM} 60%, #f7e2bb 100%);
    display: flex; flex-direction: column; align-items: center; padding: 128px 64px 58px; font-family: "Segoe UI", system-ui, sans-serif; }}
  .poster::before {{ content: ""; position: absolute; inset: 20px; border: 4px solid {MAROON}; pointer-events: none; }}
  .poster::after {{ content: ""; position: absolute; inset: 32px; border: 3px dotted {MARIGOLD}; pointer-events: none; }}
  .toran {{ position: absolute; top: 16px; left: 0; width: 1080px; z-index: 2; }}
  h1 {{ font-family: Georgia, serif; font-size: 74px; line-height: 1; text-align: center; color: {MAROON}; white-space: nowrap; }}
  h1 em {{ color: {MARIGOLD}; }}
  .sub {{ font-size: 28px; margin-top: 12px; font-style: italic; font-family: Georgia, serif; }}
  .sub b {{ color: {SINDOOR}; font-style: normal; letter-spacing: .3em; }}
  svg.scene {{ width: 100%; margin: auto 0; }}
  .ribbon {{ display: flex; align-items: center; gap: 14px; white-space: nowrap; font-family: "Nirmala UI", sans-serif; font-weight: 600; font-size: 23px;
    color: #fff; background: {TEAL}; padding: 10px 26px; border-radius: 999px; }}
  .ribbon i {{ width: 8px; height: 8px; border-radius: 50%; background: {HALDI}; flex: none; }}
  .sb {{ display: none; }}
  .story .sb {{ display: inline; }}
  .story {{ height: 1920px; padding-top: 260px; padding-bottom: 200px; }}
  .story h1 {{ font-size: 96px; white-space: normal; }}
  .story .sub {{ font-size: 34px; margin-top: 18px; }}
</style>
</head>
<body>
<div class="poster" id="poster">
  {top}
  <h1>Kuch toh <em>pak</em><br class="sb"> raha hai…</h1>
  <p class="sub">Connect the dots <b>• • •</b> can you guess?</p>
  {scene}
  <p class="ribbon">{ribbon}</p>
</div>
<script>if (location.hash === "#story") document.getElementById("poster").classList.add("story");</script>
</body>
</html>
'''
pathlib.Path(__file__).with_name("poster.html").write_text(html, encoding="utf-8")
print("written")
