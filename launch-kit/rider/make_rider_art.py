"""The bold delivery poster (no logo or brand name until the launch): a grinning rider coming straight at you, leaning into a turn, with an oversized delivery box.
Screen-print look: colour layer printed slightly off the ink lines, hand-wobbled lines, halftone dots and paper grain.
Writes rider_art.html; shoot_rider_art.py makes the PNGs."""
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent

INK = "#2a1d17"
TERRA, TERRA_LIGHT, TERRA_DARK = "#b84a27", "#c45a33", "#97391b"
CREAM, PAPER = "#faf6ee", "#fffaf2"
TEAL, TEAL_D, GOLD = "#0e4b45", "#0a3833", "#f2ae1c"
STEEL, STEEL_D = "#dfe4e6", "#b3bdc2"
SKIN, JEANS, TYRE = "#c98e63", "#34465e", "#2b2522"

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
FONT = "font-family=\"'Jakarta', 'Segoe UI', Arial, sans-serif\" font-weight=\"800\""
SW = 4.5  # ink line weight


# Screen-print look: each shape's colour is printed a little off its ink line. A shape is drawn twice: colour only, nudged,
# then ink only, so later shapes still cover earlier ones. class "k": a solid ink shape, printed once.
NUDGE = 'transform="translate(3 2.5)"'


def dual(s, fill, sw):
    if fill == "none":
        return s
    if not sw:
        return f'<g {NUDGE}>{s}</g>'
    return f'<g class="f" {NUDGE}>{s}</g><g class="l">{s}</g>'


def P(d, fill="none", sw=SW, extra="", cls=""):
    s = f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
    return s if cls == "k" else dual(s, fill, sw)


def E(cx, cy, rx, ry, fill, sw=SW, extra=""):
    return dual(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>', fill, sw)


def R(x, y, w, h, fill, sw=SW, rx=0, extra=""):
    return dual(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>', fill, sw)


def tube(pts, fill, w):
    d = "M " + " L ".join(f"{x} {y}" for x, y in pts)
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 2 * SW}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path {NUDGE} d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def line(d, color, w):
    """A coloured line with no ink edge."""
    return f'<path {NUDGE} d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def mirror(svg):
    return f'<g transform="scale(-1 1)">{svg}</g>'


def mark(x, y, height, ink):
    s = height / 252
    return f'<g transform="translate({x} {y}) scale({s:.4f})"><path fill="{ink}" d="{HANDLE_AND_TIERS}"/><path fill="{GOLD}" d="{LID}"/></g>'


def wordmark(x, base, width, ink):
    return f'<path fill="{ink}" fill-rule="evenodd" transform="translate({x} {base}) scale({width / 918.9:.4f})" d="{WORDMARK}"/>'


def logo(x, y, height, ink):
    s = height / 252
    return (f'<g transform="translate({x} {y}) scale({s:.4f})"><path fill="{ink}" d="{HANDLE_AND_TIERS}"/><path fill="{GOLD}" d="{LID}"/>'
            f'<path fill="{ink}" fill-rule="evenodd" transform="translate(222 198) scale(1.06)" d="{WORDMARK}"/></g>')


def heart(cx, cy, s):
    return (f'<path transform="translate({cx} {cy}) scale({s})" d="M 0 12 C -26 -6 -22 -30 -8 -30 C -2 -30 0 -24 0 -20 '
            f'C 0 -24 2 -30 8 -30 C 22 -30 26 -6 0 12 Z" fill="{CREAM}" stroke="{INK}" stroke-width="{SW / s:.2f}" stroke-linejoin="round"/>')


def half_side(side):
    """The parts that come in pairs, drawn for the left side; mirrored for the right."""
    o = []
    # mirror on its stalk
    o.append(P("M -205 30 L -240 -70", sw=7))
    o.append(E(-248, -96, 32, 24, STEEL_D, extra='transform="rotate(-14 -248 -96)"') + line("M -266 -104 Q -256 -114 -238 -112", PAPER, 5))
    # leg: thigh, shin, shoe
    o.append(tube([(-62, 60), (-142, 132)], JEANS, 46) + tube([(-142, 132), (-130, 262)], JEANS, 38))
    o.append(P("M -162 262 L -100 262 Q -90 290 -110 294 L -172 294 Q -178 274 -162 262 Z", TYRE) + R(-176, 290, 82, 9, CREAM, 3, 4))
    return "".join(o)


def half_arm():
    o = [P("M -104 -84 Q -152 -80 -172 -38 L -136 -12 Q -120 -40 -98 -40 Z", GOLD),
         line("M -170 -36 L -138 -12", TEAL, 10),
         tube([(-150, -26), (-200, 4), (-244, 30)], SKIN, 38)]
    return "".join(o)


def rider():
    """Facing the viewer, on a grid centred on the chest; the front tyre touches y = 430."""
    o = []
    # the box, bigger than the rider, with steam that curls into a heart
    o.append(line("M 178 -406 Q 166 -420 180 -434", CREAM, 7) + line("M 216 -400 Q 206 -412 218 -424", CREAM, 6))
    o.append(heart(250, -444, 1.2))
    o.append(P("M 190 -400 L 224 -382 L 224 -76 L 190 -60 Z", TEAL_D))
    o.append(R(-190, -400, 380, 340, TEAL, rx=12))
    o.append(R(-190, -400, 380, 36, GOLD, rx=10))
    o.append(R(-172, -350, 344, 278, "none", 3, 8, f'stroke="{CREAM}" stroke-opacity=".45" stroke-dasharray="10 8"'))
    # food printed on the bag: round photo stickers with a cream rim
    for img, cx, cy, r in (("food-palak-dal", -118, -302, 50), ("stage-2-idli", 0, -304, 52), ("food-papaya", 118, -302, 50),
                           ("stage-1-soup", 134, -168, 46)):
        o.append(E(cx, cy, r + 8, r + 8, CREAM, 4)
                 + f'<image href="food/{img}.png" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}"/>')
    o.append(P("M -70 -400 Q 0 -446 70 -400", sw=8))
    # the prescription, taped to the box
    o.append('<g transform="translate(-148 -178) rotate(-12)">' + R(-40, -50, 80, 100, PAPER, 4, 3)
             + f'<text x="-28" y="-12" {FONT} font-size="32" fill="{TERRA}">Rx</text>'
             + P("M -28 4 H 28 M -28 18 H 22 M -28 32 H 26", sw=3.5)
             + R(-22, -62, 44, 18, "#f6d98f", 0, 2, 'fill-opacity=".9" transform="rotate(4)"') + "</g>")
    # handlebar, mirrors and legs behind the front of the bike
    o.append(tube([(-300, 40), (-150, 26), (150, 26), (300, 40)], "#4a4440", 12))
    o.append(half_side(-1) + mirror(half_side(1)))
    # shirt, neck, sleeves and arms
    o.append(R(-24, -104, 48, 44, SKIN))
    o.append(P("M -112 -86 Q 0 -114 112 -86 L 96 72 Q 0 88 -96 72 Z", GOLD))
    o.append(line("M -36 -102 Q 0 -72 36 -102", TEAL, 10))
    o.append(E(0, -18, 34, 34, TEAL) + heart(0, -10, 1.1))
    o.append(half_arm() + mirror(half_arm()))
    o.append(tube([(-312, 42), (-262, 36)], TYRE, 22) + mirror(tube([(-312, 42), (-262, 36)], TYRE, 22)))
    o.append(E(-252, 34, 27, 24, SKIN) + E(252, 34, 27, 24, SKIN))
    # head: helmet, big grin
    o.append(E(0, -160, 64, 72, SKIN))
    o.append(E(-40, -126, 13, 8, "#e07a55", 0, 'fill-opacity=".55"') + E(40, -126, 13, 8, "#e07a55", 0, 'fill-opacity=".55"'))
    o.append(P("M -42 -176 Q -27 -188 -12 -177", sw=5.5) + P("M 42 -176 Q 27 -188 12 -177", sw=5.5))
    o.append(P("M -42 -152 Q -27 -166 -12 -152", sw=5.5) + P("M 42 -152 Q 27 -166 12 -152", sw=5.5))
    o.append(P("M -4 -142 Q 8 -128 -2 -122", sw=4.5))
    o.append(P("M -34 -104 Q 0 -54 34 -104 Z", "#7a2a1a") + P("M -30 -103 Q 0 -94 30 -103 L 27 -95 Q 0 -87 -27 -95 Z", PAPER, 2.5))
    o.append(P("M -38 -110 Q -20 -124 0 -114 Q 20 -124 38 -110 Q 20 -104 0 -108 Q -20 -104 -38 -110 Z", INK, 3, cls="k"))
    o.append(P("M -76 -148 Q -80 -238 0 -242 Q 80 -238 76 -148 L 62 -126 L 56 -180 Q 0 -198 -56 -180 L -62 -126 Z", TEAL))
    o.append(line("M 0 -240 V -197", GOLD, 14))
    o.append(P("M -64 -202 Q 0 -226 64 -202 L 60 -186 Q 0 -208 -60 -186 Z", "#5d8c87"))
    o.append(P("M -62 -130 Q -52 -96 -22 -88", sw=3) + P("M 62 -130 Q 52 -96 22 -88", sw=3))
    # front of the bike: tyre, fork, mudguard, cowl, headlight, indicators
    o.append(R(-40, 228, 80, 202, TYRE, rx=38) + "".join(line(f"M -22 {y} H 22", "#5a524d", 5) for y in range(256, 420, 24)))
    o.append(R(-60, 150, 22, 130, STEEL) + R(38, 150, 22, 130, STEEL))
    o.append(P("M -56 266 Q 0 222 56 266 L 52 294 Q 0 262 -52 294 Z", GOLD))
    o.append(E(0, 100, 108, 108, GOLD, 0, 'fill-opacity=".3"'))
    o.append(P("M -86 30 Q 0 8 86 30 Q 96 124 52 172 L -52 172 Q -96 124 -86 30 Z", TYRE))
    o.append(line("M -72 46 Q 0 28 72 46", GOLD, 7))
    o.append(E(0, 100, 52, 52, PAPER) + E(0, 100, 34, 34, "#fff3c4", 3))
    o.append(E(-104, 72, 17, 12, "#f08a24") + E(104, 72, 17, 12, "#f08a24"))
    return "".join(o)


def sunburst(cx, cy, n=28, r=2400):
    o = []
    for k in range(0, n, 2):
        a1, a2 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        o.append(f"M {cx} {cy} L {cx + r * math.cos(a1):.0f} {cy + r * math.sin(a1):.0f} L {cx + r * math.cos(a2):.0f} {cy + r * math.sin(a2):.0f} Z")
    return f'<path d="{" ".join(o)}" fill="{TERRA_LIGHT}"/>'


def skyline(y):
    """A low town on the horizon: roofs, a temple tower, a water tank and palms, in a darker terracotta."""
    d = (f"M -10 {y} V {y - 34} H 60 V {y - 52} H 130 V {y - 28} H 190 V {y - 60} L 214 {y - 96} L 238 {y - 60} V {y - 30} H 300 V {y - 46} "
         f"H 370 V {y - 22} H 700 V {y - 50} H 760 V {y - 70} H 830 V {y - 40} H 900 V {y - 76} H 920 V {y - 84} H 960 V {y - 76} "
         f"H 980 V {y - 36} H 1090 V {y} Z")
    palms = "".join(f'<path d="M {x} {y - 20} Q {x + 4} {y - 60} {x} {y - 92}" stroke="{TERRA_DARK}" stroke-width="6" fill="none"/>'
                    + "".join(f'<path d="M {x} {y - 92} q {dx} -12 {dx * 1.8} {6}" stroke="{TERRA_DARK}" stroke-width="7" fill="none" stroke-linecap="round"/>'
                              for dx in (-22, 22, -14, 14)) for x in (420, 640, 1040))
    return f'<path d="{d}" fill="{TERRA_DARK}"/>' + palms


def road(top, bottom, w):
    cx = w / 2
    o = [f'<path d="M {cx - 70} {top} L {cx + 70} {top} L {w + 260} {bottom} L {-260} {bottom} Z" fill="{TYRE}"/>',
         f'<path d="M {cx - 58} {top} L {-200} {bottom} M {cx + 58} {top} L {w + 200} {bottom}" stroke="{CREAM}" stroke-width="7" stroke-opacity=".85"/>']
    return "".join(o)


def speed_lines(cx, cy, r1, r2, angles):
    return "".join(
        f'<path d="M {cx + r1 * math.cos(math.radians(a)):.0f} {cy + r1 * math.sin(math.radians(a)):.0f} '
        f'L {cx + r2 * math.cos(math.radians(a)):.0f} {cy + r2 * math.sin(math.radians(a)):.0f}" stroke="{CREAM}" stroke-width="9" stroke-linecap="round"/>'
        for a in angles)


def sparkle(x, y, s, color=GOLD):
    return (f'<path transform="translate({x} {y}) scale({s})" d="M 0 -30 Q 4 -4 30 0 Q 4 4 0 30 Q -4 4 -30 0 Q -4 -4 0 -30 Z" '
            f'fill="{color}" stroke="{INK}" stroke-width="{3.5 / s:.2f}" stroke-linejoin="round"/>')


def headline(cy, size, sid):
    gap = size * 1.08
    o = [f'<g transform="rotate(-4 540 {cy})">']
    for text, y, fill in (("Doctor&#8217;s advice.", cy - gap / 2 + size * .35, CREAM), ("Amma&#8217;s taste.", cy + gap / 2 + size * .35, GOLD)):
        o.append(f'<text x="547" y="{y + 7:.0f}" text-anchor="middle" {FONT} font-size="{size}" letter-spacing="-2" fill="{INK}">{text}</text>')
        o.append(f'<text x="540" y="{y:.0f}" text-anchor="middle" {FONT} font-size="{size}" letter-spacing="-2" fill="{fill}" '
                 f'stroke="{INK}" stroke-width="3" paint-order="stroke">{text}</text>')
    o.append("</g>")
    return "".join(o)


def sticker(cx, cy, text, w):
    return (f'<g transform="rotate(3 {cx} {cy})">' + R(cx - w / 2 + 7, cy - 35 + 7, w, 70, INK, 0, 35) + R(cx - w / 2, cy - 35, w, 70, PAPER, 4.5, 35)
            + f'<text x="{cx}" y="{cy + 11}" text-anchor="middle" {FONT} font-size="31" fill="{INK}">{text}</text></g>')


HAND = "font-family=\"'Ink Free', 'Segoe Print', cursive\" font-weight=\"400\""
RED, LEAF, LEMON = "#d23b2a", "#3d6b59", "#f4d35e"


def at(x, y, svg, s=1.0, rot=0):
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{svg}</g>'


def scribble(x, y, text, size, fill=CREAM, rot=0, anchor="middle"):
    """Handwritten words with an ink edge, like marker on a sticker."""
    edge = "" if fill in (INK, TERRA) else f'stroke="{INK}" stroke-width="{size / 12:.1f}" paint-order="stroke" stroke-linejoin="round"'
    return f'<text transform="translate({x} {y}) rotate({rot})" text-anchor="{anchor}" {HAND} font-size="{size}" fill="{fill}" {edge}>{text}</text>'


def speech_bubble():
    return (P("M -186 -64 Q -186 -78 -172 -78 L 172 -78 Q 186 -78 186 -64 L 186 50 Q 186 64 172 64 L -60 64 L -170 126 L -118 64 "
              "L -172 64 Q -186 64 -186 50 Z", PAPER)
            + scribble(0, -14, "Beep beep!", 48, TERRA) + scribble(0, 40, "Hot oota coming!", 40, INK))


def no_badge(icon, label):
    """A round sticker with a struck-through icon and a ribbon label."""
    if icon == "chilli":
        art = (P("M -40 22 Q -8 34 22 8 Q 40 -8 40 -32 Q 30 -14 14 -4 Q -14 10 -40 22 Z", "#d6402b", 4)
               + P("M 40 -32 Q 46 -46 36 -52", sw=5) + E(39, -31, 8, 6, LEAF, 3.5))
    else:
        art = P("M 0 -42 Q 30 -4 28 14 A 28 28 0 0 1 -28 14 Q -30 -4 0 -42 Z", GOLD, 4) + line("M 12 2 Q 18 10 14 20", PAPER, 5)
    strike = (f'<g {NUDGE}><circle r="54" fill="none" stroke="{RED}" stroke-width="11"/>'
              f'<path d="M -38 38 L 38 -38" stroke="{RED}" stroke-width="11" stroke-linecap="round"/></g>'
              f'<circle r="60" fill="none" stroke="{INK}" stroke-width="3"/>')
    return (E(0, 0, 78, 78, CREAM) + art + strike
            + R(-90, 60, 180, 48, GOLD, rx=6) + scribble(0, 96, label, 38, INK))


def alarm_clock():
    ticks = "".join(f'<path d="M {44 * math.sin(math.radians(a)):.1f} {-44 * math.cos(math.radians(a)):.1f} '
                    f'L {50 * math.sin(math.radians(a)):.1f} {-50 * math.cos(math.radians(a)):.1f}" stroke="{INK}" stroke-width="4"/>'
                    for a in range(0, 360, 30))
    return (P("M -40 52 L -54 74 M 40 52 L 54 74", sw=7)
            + P("M -72 -42 A 30 30 0 0 1 -30 -78 Z", TEAL) + P("M 72 -42 A 30 30 0 0 0 30 -78 Z", TEAL)
            + P("M -10 -80 H 10", sw=8)
            + E(0, 0, 68, 68, TEAL) + E(0, 0, 56, 56, PAPER, 3.5) + ticks
            + P(f"M 0 0 L {-30 * math.sin(math.radians(60)):.1f} {30 * math.cos(math.radians(60)):.1f}", sw=7)
            + P("M 0 0 L 0 -42", sw=5) + E(0, 0, 6, 6, TERRA, 2.5)
            + line("M -96 -30 Q -110 0 -96 30 M -114 -44 Q -134 0 -114 44", CREAM, 6)
            + line("M 96 -30 Q 110 0 96 30 M 114 -44 Q 134 0 114 44", CREAM, 6))


def get_well(sid, n):
    rid = f"ring{sid}{n}"
    return (E(0, 0, 108, 108, GOLD) + f'<circle r="96" fill="none" stroke="{INK}" stroke-width="2.5" stroke-dasharray="6 7"/>'
            + f'<path id="{rid}" d="M -78 0 A 78 78 0 1 1 78 0 A 78 78 0 1 1 -78 0" fill="none"/>'
            + f'<text {FONT} font-size="19" fill="{INK}"><textPath href="#{rid}" textLength="482" lengthAdjust="spacing">'
              'GET WELL SOON &#8226; GET WELL SOON &#8226;</textPath></text>'
            + E(0, 0, 54, 54, TERRA) + heart(0, 8, 1.35))


def spoon():
    return (line("M -150 30 H -96 M -160 62 H -110 M -140 94 H -100", CREAM, 7)
            + f'<g transform="rotate(-30)">' + tube([(0, 0), (150, 0)], STEEL, 16) + E(-46, 0, 52, 34, STEEL)
            + P("M -84 -6 Q -66 -30 -40 -26 Q -12 -30 -6 -6 Q -20 12 -46 10 Q -74 12 -84 -6 Z", GOLD, 3.5)
            + E(-58, -14, 5, 5, LEAF, 0) + E(-34, -10, 4, 4, TERRA, 0) + "</g>"
            + E(-70, -86, 9, 12, GOLD, 3) + E(-30, -110, 6, 8, GOLD, 3) + E(-104, -60, 6, 8, GOLD, 3))


def leaf(rot=0, s=1.0):
    return at(0, 0, P("M 0 -40 Q 26 -10 0 40 Q -26 -10 0 -40 Z", LEAF, 3.5) + line("M 0 -30 V 32", "#7fae8e", 3.5), s, rot)


def lemon():
    seg = "".join(f'<path {NUDGE} d="M 0 0 L {34 * math.sin(math.radians(a)):.1f} {-34 * math.cos(math.radians(a)):.1f}" '
                  f'stroke="{PAPER}" stroke-width="5"/>' for a in range(0, 360, 45))
    return E(0, 0, 46, 46, "#e9c13d") + E(0, 0, 38, 38, LEMON, 3) + seg + E(0, 0, 6, 6, PAPER, 0)


def plus(color=CREAM):
    return line("M -14 0 H 14 M 0 -14 V 14", color, 9)


def squiggle(color=CREAM):
    return line("M -50 0 q 12 -18 25 0 t 25 0 t 25 0 t 25 0", color, 7)


def extras(sid, story):
    """The sticker elements around the rider, placed for each size."""
    if story:
        o = [at(190, 170, spoon(), 1.05), at(370, 110, leaf(30), 1.1), at(70, 300, leaf(-40), .9), at(880, 150, lemon(), 1.1),
             at(760, 80, plus()), at(1020, 470, plus(GOLD)), at(60, 690, plus()),
             at(855, 845, speech_bubble(), .88),
             at(126, 905, alarm_clock(), .85), scribble(118, 1018, "8 AM &amp; 7 PM", 35), scribble(126, 1066, "sharp!", 40, GOLD, -4),
             at(148, 1700, no_badge("drop", "zero oil"), 1, -10), at(352, 1762, no_badge("chilli", "zero spice"), 1, 8),
             at(905, 1740, get_well(sid, 1), 1, -12), scribble(650, 1862, "vroom!", 60, CREAM, -6)]
    else:
        o = [at(170, 95, spoon(), .8), at(330, 62, leaf(30), .85), at(56, 150, leaf(-40), .7), at(905, 72, lemon(), .85),
             at(790, 50, plus()), at(1035, 360, plus(GOLD), .8), at(60, 470, plus(), .8),
             at(880, 560, speech_bubble(), .8),
             at(124, 610, alarm_clock(), .72), scribble(124, 708, "8 AM &amp; 7 PM", 36), scribble(124, 748, "sharp!", 36, GOLD, -4),
             at(118, 1150, no_badge("drop", "zero oil"), .82, -10), at(300, 1215, no_badge("chilli", "zero spice"), .82, 8),
             at(925, 1195, get_well(sid, 1), .88, -12), scribble(705, 1318, "vroom!", 52, CREAM, -6)]
    return "".join(o)


def element_sheet():
    """Each element on its own transparent canvas, for exporting as PNG."""
    items = [("speech-bubble", speech_bubble(), 440, 300), ("zero-oil", no_badge("drop", "zero oil"), 240, 260),
             ("zero-spice", no_badge("chilli", "zero spice"), 240, 260), ("alarm-clock", alarm_clock(), 300, 220),
             ("get-well-soon", get_well("el", 1), 240, 240), ("flying-spoon", spoon(), 360, 300), ("curry-leaf", leaf(20), 120, 120),
             ("lemon", lemon(), 120, 120)]
    out = []
    for name, svg, w, h in items:
        cy = h / 2 - (20 if name.startswith("zero") else 0) + (10 if name == "speech-bubble" else 0)
        out.append(f'<svg class="el" id="el-{name}" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
                   f'<defs><filter id="handel{name}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" '
                   f'baseFrequency=".035" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="3.2"/></filter></defs>'
                   f'<g filter="url(#handel{name})">{at(w / 2, cy, svg)}</g></svg>')
    return "".join(out)


def poster(h, sid):
    story = h > 1500
    w = 1080
    burst_y = 900 if story else 560
    horizon = 960 if story else 640
    ry, rs = (1215, 1.08) if story else (845, .92)
    o = [f'<svg id="{sid}" xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
         "<defs>",
         f'<filter id="hand{sid}" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="7"/>'
         f'<feDisplacementMap in="SourceGraphic" scale="3.2"/></filter>',
         f'<filter id="grain{sid}"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/><feColorMatrix type="saturate" values="0"/>'
         f'<feComponentTransfer><feFuncA type="table" tableValues="0 .5"/></feComponentTransfer></filter>',
         f'<pattern id="dots{sid}" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(20)"><circle cx="7" cy="7" r="2.6" fill="{INK}"/></pattern>',
         f'<radialGradient id="fade{sid}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>',
         f'<mask id="dotmask{sid}"><circle cx="40" cy="{h - 60}" r="420" fill="url(#fade{sid})"/><circle cx="{w - 20}" cy="60" r="380" fill="url(#fade{sid})"/></mask>',
         "</defs>",
         f'<rect width="{w}" height="{h}" fill="{TERRA}"/>',
         sunburst(540, burst_y),
         f'<rect width="{w}" height="{h}" fill="url(#dots{sid})" fill-opacity=".22" mask="url(#dotmask{sid})"/>',
         skyline(horizon), road(horizon, h, w),
         speed_lines(540, ry - 40 * rs, 400 * rs, 520 * rs, (150, 165, -15, 0, 30, 15)),
         ]
    art = f'<g transform="translate(540 {ry}) scale({rs}) rotate(-7 0 430)">{rider()}</g>'
    o.append(f'<g filter="url(#hand{sid})">{art}</g>')
    o.append(headline(470 if story else 270, 112 if story else 104, sid))
    o.append(sparkle(1000, 290 if story else 160, .9) + sparkle(96, 600 if story else 420, .6, CREAM))
    o.append(f'<g filter="url(#hand{sid})">{extras(sid, story)}</g>')
    o.append(f'<rect width="{w}" height="{h}" filter="url(#grain{sid})" opacity=".35" style="mix-blend-mode:multiply"/>')
    o.append("</svg>")
    return "".join(o)


html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Rider poster, bold</title>
<style>
@font-face {{ font-family: 'Jakarta'; src: url('jakarta-latin.woff2') format('woff2'); font-weight: 200 800; }}
body {{ margin: 0; background: transparent; }} svg {{ display: block; margin: 0 0 40px; }}
.f > * {{ stroke: none !important; }}
.l > * {{ fill: none !important; }}
</style></head><body>
{poster(1350, 'post')}
{poster(1920, 'story')}
<script>document.fonts.ready.then(() => document.body.dataset.ready = '1');</script>
</body></html>"""

(HERE / "rider_art.html").write_text(html, encoding="utf-8")
elements_html = html[:html.index("<body>")] + "<body>" + element_sheet() + "<script>document.fonts.ready.then(() => document.body.dataset.ready = '1');</script></body></html>"
(HERE / "elements.html").write_text(elements_html, encoding="utf-8")
print("wrote", HERE / "rider_art.html")
