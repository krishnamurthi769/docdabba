"""The home page's kitchen scene: a cook in the middle, belts carrying dabbas to the dietitian's counter on the left and to a family's
table on the right. Flat colours and ink lines in the site's palette. Writes frontend/public/images/kitchen-scene.svg."""
import math
import pathlib

INK = "#2a1d17"
TERRA, TERRA_D, TERRA_L, BLUSH = "#b84a27", "#8f3a1f", "#e07a55", "#f6dccf"
CREAM, PAPER = "#faf6ee", "#fffaf2"
TEAL, TEAL_L, SAGE, GOLD = "#0e4b45", "#2f7a72", "#3d6b59", "#f2ae1c"
STEEL, STEEL_D = "#dfe4e6", "#b3bdc2"
SKIN1, SKIN2, SKIN3 = "#e3a77c", "#c98e63", "#d39a72"
HAIR = "#2a1d17"
FONT = 'font-family="Segoe UI, Arial, sans-serif" font-weight="800"'


def P(d, fill="none", sw=3, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def E(cx, cy, rx, ry, fill, sw=3, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>'


def R(x, y, w, h, fill, sw=3, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>'


def arm(pts, fill, w=13):
    """A rounded arm along the points: ink under, colour over."""
    d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 6}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def label(cx, cy, text, w):
    return (R(cx - w / 2, cy - 15, w, 30, PAPER, 2.5, 4)
            + f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" {FONT} font-size="13" letter-spacing="1.5" fill="{INK}">{text}</text>')


def dabba(x, y, s=1.0):
    """A small closed three-tier dabba standing at (x, y)."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            + R(-12, -12, 24, 12, STEEL, 2.2, 2) + R(-12, -24, 24, 12, STEEL, 2.2, 2) + R(-12, -36, 24, 12, STEEL, 2.2, 2)
            + P("M -13 -36 Q 0 -46 13 -36 Z", GOLD, 2.2) + P("M -15 -30 V -4 M 15 -30 V -4", sw=2.2) + P("M -6 -44 Q 0 -54 6 -44", sw=2.2) + "</g>")


def bowl(cx, base, w, food):
    return P(f"M {cx - w / 2} {base - 14} Q {cx} {base + 8} {cx + w / 2} {base - 14} Z", STEEL, 2.5) + E(cx, base - 14, w / 2, 4.5, food, 2.2)


def belt(d):
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#fbeee6" stroke-width="27" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#e3c9bd" stroke-width="27" stroke-dasharray="2.5 10"/>')


def scene():
    o = [f'<circle cx="390" cy="320" r="250" fill="{BLUSH}"/>']
    # prescription pinned on the wall
    o.append(f'<g transform="rotate(-6 95 145)">{R(55, 92, 82, 104, PAPER, 2.5, 3)}'
             f'<text x="68" y="128" {FONT} font-size="26" fill="{TERRA}">Rx</text>'
             + P("M 68 142 H 124 M 68 154 H 118 M 68 166 H 124 M 68 178 H 104", sw=2) + E(96, 92, 5, 5, TERRA, 2) + "</g>")
    # clock at eight
    o.append(E(680, 92, 27, 27, PAPER, 3) + P("M 680 92 L 680 72 M 680 92 L 665 101", sw=3) + E(680, 92, 2.5, 2.5, INK, 1))
    for k in range(12):
        a = math.radians(k * 30)
        o.append(f'<circle cx="{680 + 21 * math.sin(a):.1f}" cy="{92 - 21 * math.cos(a):.1f}" r="1.6" fill="{INK}"/>')
    # shelf with jars and a plant
    o.append(R(596, 196, 150, 9, "#a8714a", 2.5))
    o.append(R(606, 160, 26, 36, CREAM, 2.5, 4) + R(604, 152, 30, 10, TERRA, 2.5, 2) + E(619, 182, 8, 6, GOLD, 0))
    o.append(R(642, 168, 22, 28, CREAM, 2.5, 4) + R(640, 161, 26, 9, TEAL_L, 2.5, 2) + E(653, 186, 6, 5, SAGE, 0))
    o.append(P("M 690 196 L 694 172 L 726 172 L 730 196 Z", TERRA_L, 2.5))
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a)
        o.append(P(f"M 710 172 Q {710 + 14 * math.sin(r) - 4} {150} {710 + 30 * math.sin(r)} {140 + abs(a) / 3}", sw=2.5))
        o.append(E(710 + 30 * math.sin(r), 140 + abs(a) / 3, 7, 4.5, SAGE, 2, f'transform="rotate({a} {710 + 30 * math.sin(r):.1f} {140 + abs(a) / 3:.1f})"'))
    # lamps
    for x in (300, 500):
        o.append(P(f"M {x} 0 V 136", sw=2.5) + P(f"M {x - 24} 160 Q {x - 22} 136 {x} 134 Q {x + 22} 136 {x + 24} 160 Z", TERRA, 3))
        o.append(f'<path d="M {x - 30} 166 L {x - 52} 220 L {x + 52} 220 L {x + 30} 166 Z" fill="{GOLD}" fill-opacity=".14"/>')
        o.append(E(x, 162, 7, 4, "#fff6cf", 2))
    # awning
    for k in range(16):
        o.append(f'<rect x="{240 + k * 20}" y="96" width="20" height="22" fill="{TERRA if k % 2 == 0 else PAPER}"/>')
        o.append(f'<path d="M {240 + k * 20} 118 a 10 10 0 0 0 20 0 Z" fill="{TERRA if k % 2 == 0 else PAPER}" stroke="{INK}" stroke-width="2.5"/>')
    o.append(R(240, 96, 320, 22, "none", 3))
    o.append(R(232, 88, 336, 10, TERRA_D, 3, 3))
    for x in (300, 500):
        o.append(P(f"M {x} 128 V 136", sw=2.5) + P(f"M {x - 24} 160 Q {x - 22} 136 {x} 134 Q {x + 22} 136 {x + 24} 160 Z", TERRA, 3) + E(x, 162, 7, 4, "#fff6cf", 2))

    # ---- the cook
    o.append(E(400, 160, 37, 35, HAIR, 3))
    o.append(E(400, 122, 15, 13, HAIR, 3))
    o.append(R(391, 194, 18, 20, SKIN1, 3, 3))
    o.append(P("M 362 212 Q 400 198 438 212 Q 456 236 452 276 L 348 276 Q 344 236 362 212 Z", TEAL_L))
    o.append(P("M 380 214 L 420 214 L 428 276 L 372 276 Z", TERRA))
    o.append(P("M 383 214 L 393 200 M 417 214 L 407 200", sw=3))
    o.append(R(390, 238, 20, 14, TERRA_D, 2.5, 2))
    o.append(E(368, 170, 6, 9, SKIN1, 2.5) + E(432, 170, 6, 9, SKIN1, 2.5))
    o.append(E(400, 170, 32, 34, SKIN1, 3))
    o.append(P("M 368 160 Q 372 134 400 132 Q 428 134 432 160 Q 418 146 400 146 Q 382 146 368 160 Z", HAIR, 3))
    o.append(P("M 370 150 Q 400 120 430 150 L 428 156 Q 400 134 372 156 Z", TERRA, 3))
    o.append(P("M 428 148 Q 446 140 450 128 M 430 152 Q 452 152 456 142", TERRA, 3))
    o.append(P("M 382 172 Q 388 164 394 172 M 406 172 Q 412 164 418 172", sw=3))
    o.append(P("M 387 186 Q 400 200 413 186 Q 400 192 387 186 Z", "#9a2f2a", 2.5))
    o.append(f'<circle cx="400" cy="158" r="3" fill="{TERRA}"/>')
    o.append(f'<ellipse cx="381" cy="184" rx="6" ry="3.5" fill="#e0736a" fill-opacity=".45"/><ellipse cx="419" cy="184" rx="6" ry="3.5" fill="#e0736a" fill-opacity=".45"/>')
    o.append(f'<circle cx="368" cy="180" r="3" fill="{GOLD}" stroke="{INK}" stroke-width="1.5"/><circle cx="432" cy="180" r="3" fill="{GOLD}" stroke="{INK}" stroke-width="1.5"/>')
    # belts start under the counter
    o.append(belt("M 330 320 C 330 392 240 380 236 428"))
    o.append(belt("M 470 320 C 470 392 560 380 566 428"))
    # counter
    o.append(R(236, 262, 328, 16, TERRA_D, 3, 3))
    o.append(R(246, 278, 308, 66, TERRA, 3))
    o.append(P("M 300 286 V 336 M 500 286 V 336", sw=2.5))
    o.append(label(400, 311, "KITCHEN", 120))
    # trays and the pot on the counter
    for x, food, name in ((256, GOLD, "DAL"), (304, "#7fa55a", "PALAK")):
        o.append(R(x, 246, 42, 16, STEEL, 2.5, 2) + R(x + 3, 243, 36, 7, food, 2, 2))
    o.append(P("M 454 222 L 458 262 L 512 262 L 516 222 Z", STEEL) + E(485, 222, 31, 6, "#f0f2f3", 3))
    o.append(P("M 446 230 h 8 M 516 230 h 8", sw=4))
    for d, op in (("M 478 214 C 466 196 492 186 480 166 C 472 152 490 142 496 130", .7), ("M 496 214 C 508 196 486 184 504 164", .55)):
        o.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-opacity="{op}" stroke-width="2.5" stroke-linecap="round"/>')
    o.append(arm([(436, 216), (460, 244), (478, 220)], TEAL_L) + E(478, 218, 7, 7, SKIN1, 2.5) + P("M 482 214 L 494 238", sw=4))
    o.append(arm([(364, 216), (348, 246), (370, 258)], TEAL_L) + E(372, 258, 7, 7, SKIN1, 2.5))

    # ---- belts from the kitchen to both counters, with dabbas riding them
    o.append(dabba(290, 392, .9) + dabba(514, 394, .9))
    o.append(P("M 268 368 l -8 -6 M 264 380 l -10 0 M 538 368 l 8 -6 M 542 380 l 10 0", sw=2.5))

    # ---- the dietitian, checking the plan
    o.append(P("M 116 354 C 96 360 92 380 102 396 C 108 380 112 368 122 362 Z", HAIR, 3))
    o.append(E(150, 336, 34, 32, HAIR, 3))
    o.append(P("M 112 384 Q 150 370 188 384 Q 200 406 200 432 L 100 432 Q 100 406 112 384 Z", PAPER))
    o.append(P("M 138 380 L 150 402 L 162 380 Z", TEAL))
    o.append(P("M 130 384 L 146 424 M 170 384 L 154 424", sw=2.5))
    o.append(R(142, 366, 16, 16, SKIN2, 3, 3))
    o.append(E(150, 342, 30, 31, SKIN2, 3))
    o.append(P("M 120 336 Q 124 308 152 308 Q 178 310 182 334 Q 164 318 140 324 Q 128 328 120 336 Z", HAIR, 3))
    o.append(E(139, 344, 9, 8, "#ffffff", 2.5, 'fill-opacity=".35"') + E(161, 344, 9, 8, "#ffffff", 2.5, 'fill-opacity=".35"') + P("M 148 344 h 4", sw=2.5))
    o.append(f'<circle cx="140" cy="345" r="2.6" fill="{INK}"/><circle cx="162" cy="345" r="2.6" fill="{INK}"/>')
    o.append(P("M 131 331 q 7 -4 13 0 M 156 331 q 7 -4 13 0", sw=2.5))
    o.append(P("M 143 360 Q 151 366 159 360", sw=2.5))
    o.append(f'<circle cx="150" cy="324" r="2.6" fill="{TERRA}"/>')
    o.append(P("M 112 312 l -8 -10 M 106 326 l -12 -2 M 190 312 l 8 -10", sw=2.5))
    # clipboard and pen
    o.append(arm([(118, 390), (104, 414), (96, 396)], PAPER, 12))
    o.append(f'<g transform="rotate(-12 92 392)">{R(70, 364, 44, 56, "#a8714a", 3, 3)}{R(75, 372, 34, 44, PAPER, 2, 1)}'
             + P("M 80 384 l 4 4 l 7 -8 M 80 398 l 4 4 l 7 -8 M 95 386 h 9 M 95 400 h 9 M 80 410 h 24", sw=2) + R(84, 360, 16, 8, STEEL, 2, 2) + "</g>")
    o.append(arm([(182, 390), (204, 410), (222, 402)], PAPER, 12) + E(224, 400, 7, 7, SKIN2, 2.5) + P("M 226 396 L 240 380", TEAL, 4))
    # the left counter
    o.append(bowl(258, 430, 34, GOLD) + bowl(286, 430, 30, "#7fa55a"))
    o.append(E(262, 376, 15, 15, SAGE, 3) + P("M 255 376 l 5 5 l 9 -10", sw=3.5, extra='stroke="#fff"').replace(f'stroke="{INK}" stroke-width="3.5"', 'stroke-width="3.5"'))
    o.append(R(26, 426, 284, 14, TERRA_D, 3, 3))
    o.append(R(36, 440, 264, 100, TERRA, 3))
    o.append(label(168, 488, "DIETITIAN CHECK", 168))

    # ---- the family table: grandfather enjoying his dabba
    o.append(P("M 570 386 Q 610 372 650 386 Q 664 410 664 432 L 556 432 Q 556 410 570 386 Z", "#8a2e3b"))
    o.append(P("M 572 392 Q 610 404 648 392", GOLD, 3))
    o.append(R(602, 366, 16, 16, SKIN3, 3, 3))
    o.append(E(578, 342, 6, 9, SKIN3, 2.5) + E(642, 342, 6, 9, SKIN3, 2.5))
    o.append(E(610, 340, 30, 31, SKIN3, 3))
    o.append(P("M 580 336 Q 576 318 590 312 Q 584 326 588 338 Z", "#f4f1ea", 2.5) + P("M 640 336 Q 644 318 630 312 Q 636 326 632 338 Z", "#f4f1ea", 2.5))
    o.append(P("M 597 342 Q 602 336 607 342 M 613 342 Q 618 336 623 342", sw=3))
    o.append(P("M 596 354 Q 610 348 624 354 Q 616 360 610 356 Q 604 360 596 354 Z", "#f4f1ea", 2.5))
    o.append(P("M 602 362 Q 610 368 618 362", sw=2.5))
    o.append(P("M 596 322 q 6 -3 10 0 M 614 322 q 6 -3 10 0", sw=2.5))
    o.append(arm([(646, 392), (668, 404), (628, 374)], "#8a2e3b", 12) + E(626, 372, 7, 7, SKIN3, 2.5) + P("M 628 372 L 614 362", STEEL_D, 4) + E(612, 361, 5, 3.5, STEEL, 2))
    o.append(arm([(574, 392), (556, 414), (566, 426)], "#8a2e3b", 12) + E(568, 426, 7, 6, SKIN3, 2.5))
    o.append(P("M 664 300 C 656 290 642 294 646 306 C 648 314 664 322 664 326 C 664 322 680 314 682 306 C 686 294 672 290 664 300 Z", TERRA, 2.5))
    o.append(P("M 588 302 l -6 -10 M 634 300 l 6 -10", sw=2.5))
    o.append(bowl(512, 430, 32, "#f3e2b8") + bowl(546, 430, 30, GOLD) + dabba(700, 428, .95))
    o.append(R(672, 404, 16, 22, PAPER, 2.5, 3) + P("M 688 410 q 8 0 8 6 q 0 6 -8 6", sw=2.5))
    o.append(R(492, 426, 284, 14, TERRA_D, 3, 3).replace('x="492"', 'x="482"'))
    o.append(R(492, 440, 264, 100, TERRA, 3))
    o.append(label(624, 488, "YOUR HOME", 136))
    return "".join(o)


svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 790 560" role="img" aria-labelledby="t">'
       f'<title id="t">A cook stirs a pot in the DocDabba kitchen. Belts carry dabbas to a dietitian who checks the plan, and to a grandfather enjoying his meal at home.</title>'
       f"{scene()}</svg>")
out = pathlib.Path(__file__).resolve().parents[2] / "frontend" / "public" / "images" / "kitchen-scene.svg"
out.write_text(svg, encoding="utf-8")
print("wrote", out)
