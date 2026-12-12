"""2027 teaser in the style of an ink-and-watercolour panorama: one riverside street in Yadgir that tells the story without saying it.
A mother cooks on her veranda, two women pack tiffins, a woman rides off on a scooter, and across the lane the tiffins reach many doors,
where a family eats together. Behind: the fort on its boulder hill, the Bhima river, a temple and a small hospital.
Writes riverside.html (post 1080x1350; #story 1080x1920)."""
import math
import pathlib
import random

INK = "#3b302a"
PAPER = "#fbf8f1"
SKIN, SKIN2, SKIN3 = "#c98e63", "#b47650", "#d8a47c"
HAIR = "#2a211d"
STEEL, STEEL2 = "#d3d9dc", "#a9b3b8"
WOOD, WOOD2 = "#a8714a", "#8a5a3a"
TERRA, TERRA_L = "#c96f4d", "#e6a383"
SAND, SAND2, STONE = "#ecdcb9", "#dcc296", "#cdb594"
G1, G2, G3, G4 = "#3f6b47", "#5e8d5b", "#86ad74", "#b5cd98"
WATER, WATER2 = "#9fcfcd", "#6faeb0"
PINK, MARIGOLD, MAGENTA, MAROON, TEAL, INDIGO, PEACH, MUSTARD, CREAM = (
    "#ef9fb0", "#e9a23b", "#c2456f", "#8a2e3b", "#2f8a8a", "#4a5f9e", "#ee9f7e", "#d8aa3c", "#f4ead2")


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def P(d, fill=None, sw=1.8, op=1, line=True, color=INK):
    """A painted shape: the wash slightly off the ink line, then the line."""
    s = f'<path d="{d}" fill="{fill}" fill-opacity="{op}" transform="translate(1.1 1)"/>' if fill else ""
    if line:
        s += f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
    return s


def W(d, fill, op=.35):
    """A wash with no line: shade or light."""
    return f'<path d="{d}" fill="{fill}" fill-opacity="{op}"/>'


def L(d, sw=1.4, color=INK, op=1):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="{op}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def ell(cx, cy, rx, ry):
    return f"M {f(cx - rx)} {f(cy)} a {f(rx)} {f(ry)} 0 1 0 {f(2 * rx)} 0 a {f(rx)} {f(ry)} 0 1 0 {f(-2 * rx)} 0 Z"


def rect(x, y, w, h):
    return f"M {f(x)} {f(y)} h {f(w)} v {f(h)} h {f(-w)} Z"


def smooth(pts, closed=True):
    """Catmull-Rom through the points, as cubic Beziers."""
    n = len(pts)
    if closed:
        get = lambda i: pts[i % n]
        rng = range(n)
    else:
        get = lambda i: pts[max(0, min(n - 1, i))]
        rng = range(n - 1)
    d = f"M {f(pts[0][0])} {f(pts[0][1])}"
    for i in rng:
        p0, p1, p2, p3 = get(i - 1), get(i), get(i + 1), get(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C {f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d + (" Z" if closed else "")


def blob(cx, cy, rx, ry, n=11, jit=.12, seed=1, flat=None):
    r = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + r.uniform(-jit, jit)
        x, y = cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)
        if flat is not None:
            y = min(y, flat)
        pts.append((x, y))
    return smooth(pts)


def limb(pts, w0, w1):
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[min(i + 1, n - 1)]
        b = pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    return smooth(left + right[::-1])


def g(t, *parts):
    return f'<g transform="{t}">' + "".join(parts) + "</g>"


# ------------------------------------------------------------------ things
def tiffin(x, y, s=1.0, tiers=3):
    """A steel tiffin carrier standing at (x, y)."""
    out = []
    h, w = 13, 24
    for i in range(tiers):
        top = -h * (i + 1)
        out.append(P(rect(-w / 2, top, w, h - 1.5), STEEL, 1.3))
        out.append(W(rect(w / 2 - 7, top + 1, 6, h - 3), STEEL2, .6))
        out.append(L(f"M {-w / 2} {top + h - 1.5} h {w}", 1))
    top = -h * tiers
    out.append(P(f"M {-w / 2 - 1} {top} Q 0 {top - 9} {w / 2 + 1} {top} Z", STEEL, 1.3))
    out.append(L(f"M {-w / 2 - 3} {top + 2} V {-3} M {w / 2 + 3} {top + 2} V {-3}", 1.6))
    out.append(L(f"M {-6} {top - 6} Q 0 {top - 19} 6 {top - 6}", 1.6))
    return g(f"translate({f(x)} {f(y)}) scale({s})", *out)


def woman(x, y, s, cloth, border, top, skin=SKIN, arms=None, held="", flip=False, style="saree", bottom=MAROON,
          dupatta=PINK, flowers=True, face="front"):
    """A standing woman, feet at (x, y), about 300 units tall before scale. arms: (left points, right points) in local units."""
    o = []
    if style == "saree":
        o.append(P(f"M -12 -150 C -34 -175 -40 -205 -30 -238 L -20 -240 C -27 -205 -24 -178 -8 -160 Z", cloth))  # pallu behind, left
        o.append(P("M -21 -192 C -25 -120 -31 -60 -34 -7 Q 0 2 34 -7 C 31 -60 25 -120 21 -192 Z", cloth))
        o.append(P("M -34 -7 Q 0 2 34 -7 L 33.3 -17 Q 0 -8 -33.3 -17 Z", border, 1.3))
        o.append(L("M 3 -160 L -3 -8 M 8 -160 L 7 -6 M 13 -158 L 16 -7", 1.1, op=.7))
        o.append(W("M 10 -190 C 16 -120 22 -60 26 -10 L 33 -9 C 30 -60 25 -120 21 -190 Z", "#000", .1))
        o.append(P(ell(-11, -3, 9, 3.6), "#5a3b2a", 1.1))
        o.append(P(ell(11, -3, 9, 3.6), "#5a3b2a", 1.1))
        o.append(P("M -20 -203 L -20 -190 Q 0 -186 20 -190 L 20 -203 Z", skin, 1.3))  # waist
        o.append(P("M -6 -259 L -6 -244 L 6 -244 L 6 -259 Z", skin, 1.3))
        o.append(P("M -25 -243 C -27 -228 -23 -212 -20 -201 L 20 -201 C 23 -212 27 -228 25 -243 Q 0 -251 -25 -243 Z", top))
        o.append(P("M -25 -243 L -12 -248 C 0 -228 14 -210 24 -196 L 24 -184 L 11 -184 C 1 -205 -13 -226 -25 -238 Z", cloth))
        o.append(P("M -12 -248 C 0 -228 14 -210 24 -196 L 24 -189 C 13 -203 -1 -222 -15 -243 Z", border, 1.1))
    else:  # kurta, leggings and dupatta
        o.append(P("M -15 -120 L -14 -7 L -5 -7 L -2 -120 Z", bottom))
        o.append(P("M 2 -120 L 5 -7 L 14 -7 L 15 -120 Z", bottom))
        o.append(P(ell(-10, -3, 8, 3.4), "#5a3b2a", 1.1))
        o.append(P(ell(10, -3, 8, 3.4), "#5a3b2a", 1.1))
        o.append(P("M -6 -259 L -6 -244 L 6 -244 L 6 -259 Z", skin, 1.3))
        o.append(P("M -25 -243 C -28 -215 -24 -190 -28 -110 L 28 -110 C 24 -190 28 -215 25 -243 Q 0 -251 -25 -243 Z", cloth))
        o.append(L("M -14 -236 Q -6 -222 0 -236 M 0 -236 V -200", 1.1, op=.7))
        o.append(P("M -28 -116 L 28 -116 L 28 -110 L -28 -110 Z", border, 1))
        o.append(P("M -25 -244 C -33 -200 -34 -160 -32 -120 L -24 -122 C -25 -165 -22 -205 -17 -246 Z", dupatta, 1.3))
        o.append(P("M 25 -244 C 33 -200 34 -160 32 -120 L 24 -122 C 25 -165 22 -205 17 -246 Z", dupatta, 1.3))
    # head
    o.append(P(ell(-15, -276, 10, 9), HAIR, 1.4))
    if flowers:
        o += [f'<circle cx="{f(-22 + 3 * math.cos(a))}" cy="{f(-276 + 8 * math.sin(a))}" r="2.2" fill="#fffdf6" stroke="{INK}" stroke-width=".6"/>'
              for a in (1.2, 1.9, 2.6, 3.3, 4.0)]
    o.append(P(ell(0, -272, 16, 20), skin, 1.6))
    o.append(P(ell(-15, -271, 3, 5), skin, 1.1))
    o.append(P("M -16.5 -268 C -18 -292 0 -298 15 -284 C 17 -280 17 -276 16 -272 C 12 -283 4 -287 0 -287 C -6 -287 -12 -282 -14 -268 Z", HAIR, 1.4))
    o.append(L("M 0 -287 L -1 -294", 1, "#c4362f"))
    o.append(f'<circle cx="0.5" cy="-279.5" r="1.8" fill="#c4362f"/>')
    o.append(f'<circle cx="-15" cy="-264" r="2.2" fill="{MUSTARD}" stroke="{INK}" stroke-width=".6"/>')
    o.append(f'<ellipse cx="-4.5" cy="-272" rx="1.7" ry="1.2" fill="{INK}"/><ellipse cx="6" cy="-272" rx="1.7" ry="1.2" fill="{INK}"/>')
    o.append(L("M -7 -276 q 2.5 -1.6 5 0 M 4 -276 q 2.5 -1.6 5 0", 1, op=.8))
    o.append(L("M 1.5 -270 L 0.5 -264 L 3 -263.5", 1, op=.75))
    o.append(L("M -3 -259 Q 1 -256 5 -259", 1.2, "#7a3b2e"))
    o.append(W(ell(9, -263, 4, 2.4), "#e0736a", .25))
    o.append(held)
    if arms:
        for pts, near in ((arms[0], -1), (arms[1], 1)):
            if not pts:
                continue
            o.append(P(limb(pts, 11, 7.5), skin, 1.5))
            sx, sy = pts[0]
            ex, ey = pts[1]
            k, sw0 = (.95, 11.5) if style != "saree" else (.35, 13)
            o.append(P(limb([(sx, sy), (sx + (ex - sx) * k, sy + (ey - sy) * k)], sw0, sw0 - 1), cloth if style != "saree" else top, 1.3))
            hx, hy = pts[-1]
            o.append(P(ell(hx, hy, 5.2, 5.6), skin, 1.3))
            bx, by = ex + (hx - ex) * .8, ey + (hy - ey) * .8
            o.append(L(f"M {f(bx - 4)} {f(by - 2)} l 8 4 M {f(bx - 4)} {f(by + 1)} l 8 4", 1.6, "#c8343a" if near < 0 else "#2f6d9e"))
    t = f"translate({f(x)} {f(y)}) scale({f(-s) if flip else f(s)} {f(s)})"
    return g(t, *o)


def scooter_rider(x, y, s):
    """A woman on a scooter facing right, a crate of tiffins behind her."""
    o = []
    o.append(P("M -120 -66 C -95 -44 -70 -50 -54 -70 L -64 -80 C -80 -66 -100 -64 -112 -74 Z", PINK, 1.3))  # dupatta tail behind
    for cx in (-72, 86):
        o.append(P(ell(cx, -30, 29, 29), "#3a3432", 1.6))
        o.append(P(ell(cx, -30, 11, 11), STEEL, 1.2))
    o.append(P("M -114 -50 C -118 -92 -82 -106 -32 -104 L 12 -102 C 16 -82 14 -66 22 -60 L -100 -48 Z", TEAL))
    o.append(W("M -110 -60 C -108 -84 -86 -96 -50 -98 L -40 -90 C -78 -88 -96 -78 -100 -56 Z", "#fff", .25))
    o.append(P("M 12 -66 L 66 -66 L 70 -50 L 4 -50 Z", "#256f70"))
    o.append(P("M 52 -66 C 64 -102 74 -142 84 -170 L 100 -166 C 94 -132 86 -92 76 -52 L 62 -50 Z", TEAL))
    o.append(P("M 52 -44 C 60 -76 110 -76 118 -44 L 106 -46 C 100 -62 70 -62 64 -44 Z", TEAL, 1.5))
    o.append(P(ell(98, -158, 7.5, 7.5), CREAM, 1.3))
    o.append(L("M 74 -178 L 106 -172", 3.2))
    o.append(P("M -104 -106 C -100 -118 -24 -118 -6 -108 L -10 -100 L -102 -100 Z", "#4a3428"))
    o.append(P(rect(-134, -160, 54, 54), WOOD))  # crate on the carrier
    o.append(L("M -134 -142 h 54 M -134 -124 h 54 M -116 -160 v 54 M -98 -160 v 54", 1.1, op=.7))
    for cx in (-123, -107, -91):
        o.append(P(f"M {cx - 7} -160 Q {cx} -170 {cx + 7} -160 Z", STEEL, 1.1))
    # rider
    o.append(P("M -46 -112 C -20 -126 16 -124 26 -118 L 34 -66 L 22 -64 L 14 -104 C -6 -100 -30 -98 -46 -100 Z", MAROON))  # legs
    o.append(P(ell(30, -64, 11, 5), "#5a3b2a", 1.2))
    o.append(P("M -50 -96 C -56 -140 -48 -176 -30 -196 L -8 -196 C 6 -176 8 -140 2 -100 Z", MUSTARD))  # kurta
    o.append(P("M -48 -110 L 4 -112 L 6 -100 L -50 -98 Z", "#b2462f", 1.1))
    o.append(P("M -36 -196 C -52 -176 -70 -150 -66 -78 L -56 -78 C -58 -140 -46 -170 -26 -192 Z", PINK, 1.3))  # dupatta over shoulder
    o.append(P(limb([(-14, -188), (24, -160), (74, -176)], 11, 8), SKIN, 1.5))
    o.append(P(limb([(-14, -188), (2, -178)], 13, 12), MUSTARD, 1.2))
    o.append(P(ell(76, -176, 5.5, 5.5), SKIN, 1.3))
    o.append(P("M -24 -203 L -20 -192 L -8 -192 L -10 -204 Z", SKIN, 1.2))
    o.append(P(ell(-14, -222, 17, 19), SKIN, 1.6))
    o.append(P("M -33 -222 C -35 -250 6 -254 6 -228 C 6 -224 4 -222 2 -222 L -33 -218 Z", PINK, 1.6))  # helmet
    o.append(L("M -30 -230 Q -14 -238 2 -232", 1, op=.6))
    o.append(P("M -34 -222 C -38 -212 -36 -204 -30 -200 C -30 -206 -30 -214 -26 -220 Z", HAIR, 1.2))
    o.append(f'<ellipse cx="-2" cy="-218" rx="1.7" ry="1.2" fill="{INK}"/>')
    o.append(L("M 2 -216 L 5 -210 L 1 -209", 1, op=.7))
    o.append(L("M -3 -203 Q 0 -201 3 -204", 1.2, "#7a3b2e"))
    o.append(f'<circle cx="-4" cy="-224" r="1.6" fill="#c4362f"/>')
    o.append(L("M -140 -120 h -26 M -146 -100 h -34 M -138 -80 h -22", 1.4, op=.35))  # speed
    return g(f"translate({f(x)} {f(y)}) scale({f(s)})", *o)


def sitter(x, y, s, cloth, skin=SKIN, hair=HAIR, shawl=None, eating=True, flip=False):
    """Someone sitting cross-legged on a raised platform, a leaf plate in front."""
    o = [P(ell(0, -14, 40, 15), cloth, 1.6)]
    o.append(P("M -22 -22 C -24 -60 -20 -84 -18 -94 L 18 -94 C 20 -84 24 -60 22 -22 Z", shawl or cloth))
    o.append(P(ell(0, -116, 15, 18), skin, 1.6))
    o.append(P("M -15 -118 C -15 -138 15 -138 15 -118 C 10 -128 -8 -128 -15 -116 Z", hair, 1.3))
    if eating:
        o.append(P(limb([(14, -88), (28, -56), (6, -104)], 10, 8), skin, 1.4))
    o.append(P(limb([(-14, -88), (-26, -50), (-10, -28)], 10, 8), skin, 1.4))
    o.append(P(ell(0, 6, 30, 7), G2, 1.4))
    o.append(P(ell(-6, 4, 9, 3), "#f3e6c4", .8))
    o.append(P(ell(9, 5, 7, 2.5), MARIGOLD, .8))
    return g(f"translate({f(x)} {f(y)}) scale({f(-s) if flip else f(s)} {f(s)})", *o)


def tree(x, base, w, h, seed, trunk=WOOD2):
    o = [P(f"M {f(x - 6)} {f(base)} C {f(x - 4)} {f(base - h * .3)} {f(x - 8)} {f(base - h * .45)} {f(x - 14)} {f(base - h * .6)} "
           f"L {f(x - 6)} {f(base - h * .62)} L {f(x + 2)} {f(base - h * .5)} L {f(x + 12)} {f(base - h * .64)} L {f(x + 16)} {f(base - h * .6)} "
           f"C {f(x + 8)} {f(base - h * .45)} {f(x + 6)} {f(base - h * .3)} {f(x + 7)} {f(base)} Z", trunk, 1.5)]
    cy = base - h * .68
    o.append(P(blob(x, cy, w / 2, h * .34, 14, .14, seed), G2, 1.6))
    r = random.Random(seed)
    for _ in range(9):
        cx, cyy = x + r.uniform(-w * .32, w * .3), cy + r.uniform(-h * .22, h * .18)
        o.append(W(blob(cx, cyy, w * .14, h * .08, 8, .25, r.randint(0, 99)), G3, .55))
    for _ in range(7):
        cx, cyy = x + r.uniform(-w * .3, w * .32), cy + r.uniform(-h * .05, h * .25)
        o.append(W(blob(cx, cyy, w * .13, h * .07, 8, .25, r.randint(0, 99)), G1, .35))
    for _ in range(14):
        cx, cyy = x + r.uniform(-w * .38, w * .38), cy + r.uniform(-h * .26, h * .26)
        o.append(L(f"M {f(cx)} {f(cyy)} q 4 -4 8 0", 1, op=.45))
    return "".join(o)


def palm(x, base, h, lean=10, seed=3):
    o = [P(limb([(x, base), (x + lean * .4, base - h * .5), (x + lean, base - h)], 11, 7), "#9b7a55", 1.4)]
    for i in range(1, 9):
        yy = base - h * i / 9
        xx = x + lean * (i / 9) ** 1.6
        o.append(L(f"M {f(xx - 4)} {f(yy)} q 4 2 8 0", 1, op=.6))
    tx, ty = x + lean, base - h
    r = random.Random(seed)
    for a in (-170, -140, -110, -80, -55, -25, 5, 30, -200, 205):
        ang = math.radians(a + r.uniform(-6, 6))
        ln = h * r.uniform(.36, .46)
        ex, ey = tx + ln * math.cos(ang), ty + ln * math.sin(ang) * .55 + ln * .32
        mx, my = tx + ln * .5 * math.cos(ang), ty + ln * .5 * math.sin(ang) * .55 - ln * .1
        pts = []
        side = []
        for k in range(9):
            t = k / 8
            px = (1 - t) ** 2 * tx + 2 * (1 - t) * t * mx + t * t * ex
            py = (1 - t) ** 2 * ty + 2 * (1 - t) * t * my + t * t * ey
            wd = math.sin(math.pi * min(t, .95)) * ln * .13 * (1.25 if k % 2 else .7)
            pts.append((px, py - wd))
            side.append((px, py + wd))
        o.append(P(smooth(pts + side[::-1]), G2 if a % 2 else G1, 1.2))
        o.append(L(f"M {f(tx)} {f(ty)} Q {f(mx)} {f(my)} {f(ex)} {f(ey)}", .9, op=.6))
    return "".join(o)


def bush(cx, base, w, h, seed, flower=PINK, green=G2):
    o = [P(blob(cx, base - h / 2, w / 2, h / 2, 13, .16, seed, flat=base), green, 1.5)]
    r = random.Random(seed)
    for _ in range(6):
        o.append(W(blob(cx + r.uniform(-w * .3, w * .3), base - h * r.uniform(.4, .8), w * .14, h * .14, 7, .3, r.randint(0, 99)), G3, .5))
    if flower:
        for _ in range(int(w / 12)):
            fx, fy = cx + r.uniform(-w * .4, w * .4), base - h * r.uniform(.25, .9)
            o.append(f'<circle cx="{f(fx)}" cy="{f(fy)}" r="3.4" fill="{flower}" stroke="{INK}" stroke-width=".7"/><circle cx="{f(fx)}" cy="{f(fy)}" r="1" fill="#f6d36b"/>')
    return "".join(o)


def house(x, base, w, h, color, door_x, door_color, tank=False, window=True):
    o = [P(rect(x, base - h, w, h), color, 1.6)]
    o.append(W(rect(x + w - 18, base - h, 18, h), "#000", .07))
    o.append(P(rect(x - 3, base - h - 9, w + 6, 10), CREAM, 1.4))
    if tank:
        o.append(P(f"M {f(x + w - 38)} {f(base - h - 9)} v -18 q 12 -6 24 0 v 18 Z", "#2f2f30", 1.2))
    o.append(P(rect(door_x, base - 58, 30, 56), door_color, 1.5))
    o.append(L(f"M {f(door_x + 15)} {f(base - 56)} v 52", 1, op=.6))
    o.append(P(rect(door_x - 4, base - 3, 38, 4), STONE, 1.2))
    o.append(L(f"M {f(door_x - 4)} {f(base - 62)} q 19 -8 38 0", 1.3, "#c8343a"))  # toran
    for k in range(5):
        o.append(f'<path d="M {f(door_x - 1 + k * 8)} {f(base - 61)} l 3 5 l 3 -5 Z" fill="{G2}" stroke="{INK}" stroke-width=".6"/>')
    if window:
        wx = x + 12 if door_x > x + w / 2 else x + w - 44
        o.append(P(rect(wx, base - h + 30, 30, 28), "#5c6f7a", 1.4))
        o.append(L(f"M {f(wx + 7.5)} {f(base - h + 30)} v 28 M {f(wx + 15)} {f(base - h + 30)} v 28 M {f(wx + 22.5)} {f(base - h + 30)} v 28", .9, CREAM))
    return "".join(o)


def kolam(cx, cy, r):
    o = []
    for i in range(8):
        a = i * 45
        o.append(f'<path d="M 0 0 C {f(r * .25)} {f(-r * .35)} {f(r * .2)} {f(-r * .8)} 0 {f(-r)} C {f(-r * .2)} {f(-r * .8)} {f(-r * .25)} {f(-r * .35)} 0 0 Z" '
                 f'transform="rotate({a})" fill="{PINK if i % 2 else MARIGOLD}" fill-opacity=".85" stroke="#fffdf6" stroke-width="2.2"/>')
    o.append(f'<circle r="{f(r * .22)}" fill="{TEAL}" stroke="#fffdf6" stroke-width="2.2"/>')
    for i in range(16):
        a = math.radians(i * 22.5)
        o.append(f'<circle cx="{f(r * 1.18 * math.cos(a))}" cy="{f(r * 1.18 * math.sin(a))}" r="2.6" fill="#fffdf6"/>')
    return f'<g transform="translate({f(cx)} {f(cy)}) scale(1 .38)">' + "".join(o) + "</g>"


def fort_hill():
    o = [P("M 30 640 C 60 560 120 520 190 490 L 440 486 C 500 510 560 560 600 640 Z", STONE, 1.2, .55, line=False)]
    # the fort on top, then the boulders in front of it
    o.append(P(rect(214, 446, 214, 46), SAND2, 1.5))
    for x0 in range(214, 428, 16):
        o.append(P(rect(x0, 438, 9, 9), SAND2, 1.1))
    o.append(P(f"M 306 492 v -26 a 15 15 0 0 1 30 0 v 26 Z", "#6b5442", 1.4))
    for bx in (200, 414):
        o.append(P(rect(bx, 424, 42, 70), SAND2, 1.6))
        o.append(W(rect(bx + 26, 424, 16, 70), "#000", .1))
        for k in range(4):
            o.append(P(rect(bx + 1 + k * 11, 416, 8, 9), SAND2, 1.1))
    o.append(L("M 221 416 V 380", 1.4))
    o.append(P("M 221 380 L 246 386 L 221 393 Z", "#e08a3a", 1.1))
    o.append(P(rect(296, 410, 50, 36), SAND, 1.4))
    o.append(P("M 292 410 Q 321 380 350 410 Z", SAND, 1.4))
    o.append(W(rect(214, 474, 214, 18), "#000", .06))
    rows = [(500, [(245, 36, 24), (320, 42, 26), (392, 34, 22)]),
            (535, [(200, 40, 28), (275, 46, 32), (355, 46, 30), (432, 38, 26)]),
            (575, [(150, 42, 30), (230, 50, 34), (318, 54, 36), (405, 48, 32), (485, 40, 28)]),
            (615, [(100, 40, 28), (180, 50, 32), (268, 55, 34), (360, 52, 33), (448, 48, 30), (530, 44, 26)])]
    seed = 10
    tones = ["#c9b293", "#bea687", "#d4bf9f", "#b99f80"]
    for cy, items in rows:
        for cx, rx, ry in items:
            seed += 1
            o.append(P(blob(cx, cy, rx, ry, 10, .1, seed), tones[seed % 4], 1.5))
            o.append(W(blob(cx + rx * .25, cy + ry * .35, rx * .7, ry * .5, 9, .15, seed + 50), "#6b5542", .22))
            o.append(W(blob(cx - rx * .3, cy - ry * .35, rx * .35, ry * .25, 8, .2, seed + 90), "#fff", .3))
    o.append(L("M 330 640 q -10 -20 4 -40 q 14 -20 -2 -44 q -10 -16 6 -48", 1, op=.35))
    return "".join(o)


def far_bank():
    o = [P("M 0 600 C 120 560 260 566 420 584 C 560 600 700 560 840 566 C 960 572 1030 590 1080 586 L 1080 642 L 0 642 Z", "#d6ded0", 1.1, .8, color="#9aa69a")]
    o.append(fort_hill())
    o.append(tree(560, 642, 96, 120, 31))
    # temple
    o.append(P(rect(612, 594, 62, 48), TERRA_L, 1.5))
    o.append(P("M 616 594 L 622 568 L 664 568 L 670 594 Z", TERRA_L, 1.4))
    o.append(P("M 624 568 L 630 546 L 656 546 L 662 568 Z", TERRA_L, 1.4))
    o.append(P("M 632 546 L 637 530 L 649 530 L 654 546 Z", TERRA_L, 1.4))
    o.append(P("M 636 530 Q 643 512 650 530 Z", MARIGOLD, 1.3))
    o.append(W("M 643 530 L 650 530 L 674 594 L 674 642 L 643 642 Z", "#7a3a20", .12))
    o.append(P(f"M 634 642 v -24 a 9 9 0 0 1 18 0 v 24 Z", "#6b4232", 1.2))
    o.append(palm(712, 642, 150, 14, 5))
    o.append(tree(760, 642, 80, 96, 44))
    # a small hospital
    o.append(P(rect(806, 548, 196, 94), "#e5ecee", 1.5))
    o.append(P(rect(800, 540, 208, 10), CREAM, 1.3))
    for r_ in range(3):
        for c in range(7):
            o.append(P(rect(818 + c * 26, 560 + r_ * 24, 14, 13), "#93abb6", .9))
    o.append(P(rect(880, 616, 48, 26), "#93abb6", 1.2))
    o.append(P(rect(872, 610, 64, 7), CREAM, 1.1))
    o.append(P(rect(888, 516, 32, 26), "#ffffff", 1.2))
    o.append(P("M 900 520 h 8 v 7 h 7 v 8 h -7 v 7 h -8 v -7 h -7 v -8 h 7 Z", "#3d9a5a", 1))
    o.append(W(rect(976, 548, 26, 94), "#000", .07))
    o.append(palm(1046, 642, 170, -12, 9))
    o.append(tree(1080, 646, 90, 110, 57))
    return "".join(o)


def river():
    o = ['<rect x="0" y="640" width="1080" height="92" fill="url(#water)"/>']
    o.append(L("M 0 641 H 1080", 1.3, op=.55))
    r = random.Random(4)
    for _ in range(46):
        x, y = r.uniform(0, 1060), r.uniform(650, 726)
        o.append(L(f"M {f(x)} {f(y)} h {f(r.uniform(12, 40))}", 1.4, "#fffdf6", .75))
    for _ in range(26):
        x, y = r.uniform(0, 1060), r.uniform(652, 726)
        o.append(L(f"M {f(x)} {f(y)} h {f(r.uniform(10, 30))}", 1.1, WATER2, .7))
    for x in range(110, 560, 22):
        o.append(L(f"M {x} 648 v {r.uniform(10, 30):.0f}", 4, "#b89e80", .18))
    # a coracle
    o.append(P(ell(500, 692, 26, 9), "#8a6a48", 1.4))
    o.append(L("M 478 690 q 22 6 44 0", .9, op=.6))
    o.append(P("M 494 684 C 494 670 506 670 506 684 Z", "#e7e2d8", 1.2))
    o.append(P(ell(500, 664, 6, 7), SKIN2, 1.2))
    o.append(L("M 506 676 L 532 706", 1.8))
    o.append(L("M 476 700 h -20 M 520 702 h 24", 1, "#fffdf6", .8))
    return "".join(o)


def lane():
    o = [P(rect(0, 728, 1080, 10), STONE, 1.2)]
    o.append(f'<rect x="0" y="738" width="1080" height="420" fill="{SAND}" fill-opacity=".55"/>')
    o.append(tree(70, 846, 150, 170, 61))
    o.append(palm(200, 850, 190, 16, 12))
    o.append(tree(380, 862, 130, 190, 71))
    colors = ["#a9c9d6", "#f1c7a0", "#f2dd8e", "#c7d9ae", "#eab8b8"]
    doors = [TEAL, MAROON, INDIGO, "#2f6d4e", MAROON]
    hs = [118, 132, 122, 136, 120]
    for i in range(5):
        x = 448 + i * 127
        dx = x + (78 if i % 2 else 22)
        o.append(house(x, 862, 120, hs[i], colors[i], dx, doors[i], tank=i in (1, 3)))
    # deliveries reaching many doors
    o.append(woman(668, 858, .21, "#7d8fb5", "#3d4f8a", "#7d8fb5", SKIN3, arms=([(-23, -238), (-36, -204), (-52, -196)], [(23, -238), (30, -200), (28, -160)]),
                   flowers=False))
    o.append(woman(626, 860, .22, MUSTARD, MAROON, G2, SKIN2, arms=([(-23, -238), (-30, -200), (-24, -170)], [(23, -238), (40, -206), (58, -196)]), flowers=False))
    o.append(tiffin(626 + 13, 818, .5))
    o.append(g("translate(760 860) scale(.3)", scooter_bits()))
    o.append(P(rect(828, 840, 112, 22), STONE, 1.3))
    o.append(sitter(850, 842, .28, "#f3efe6", SKIN2, "#d8d4cc", shawl="#b0473a"))
    o.append(sitter(884, 842, .22, "#5e8fc0", SKIN3))
    o.append(woman(916, 858, .21, MAGENTA, MARIGOLD, MARIGOLD, SKIN, arms=([(-23, -238), (-40, -200), (-52, -190)], [(23, -238), (30, -200), (26, -160)]), flowers=False))
    o.append(woman(1022 - 30, 860, .22, TEAL, MARIGOLD, MARIGOLD, SKIN2, arms=([(-23, -238), (-36, -208), (-46, -214)], [(23, -238), (30, -200), (24, -170)]),
                   flip=False, flowers=False))
    o.append(tiffin(1022 - 30 + 16 + 4, 822, .45))
    return "".join(o)


def scooter_bits():
    o = []
    for cx in (-72, 86):
        o.append(P(ell(cx, -30, 29, 29), "#3a3432", 3))
    o.append(P("M -114 -50 C -118 -92 -82 -106 -32 -104 L 12 -102 C 16 -82 14 -66 22 -60 L -100 -48 Z", PINK, 3))
    o.append(P("M 12 -66 L 66 -66 L 70 -50 L 4 -50 Z", "#c06a80", 3))
    o.append(P("M 52 -66 C 64 -102 74 -142 84 -170 L 100 -166 C 94 -132 86 -92 76 -52 L 62 -50 Z", PINK, 3))
    o.append(P(rect(-134, -160, 54, 54), WOOD, 3))
    o.append(L("M 74 -178 L 106 -172", 6))
    return "".join(o)


def railing(y0):
    o = [f'<rect x="330" y="{y0 - 120}" width="750" height="120" fill="{G2}" fill-opacity=".0"/>']
    for k, cx in enumerate(range(360, 1100, 90)):
        o.append(bush(cx, y0 - 30, 120, 86, 80 + k, flower=PINK if k % 2 else "#fffdf6"))
    o.append(P(rect(330, y0 - 34, 760, 34), SAND2, 1.5))
    o.append(P(rect(326, y0 - 40, 768, 8), CREAM, 1.3))
    for px in range(340, 1090, 150):
        o.append(P(rect(px, y0 - 58, 20, 58), CREAM, 1.4))
        o.append(P(ell(px + 10, y0 - 62, 9, 6), CREAM, 1.2))
    return "".join(o)


def veranda():
    o = [P(rect(-10, 860, 350, 330), "#efe0c2", 1.6)]
    o.append(W(rect(260, 860, 80, 330), "#000", .06))
    o.append(P(rect(40, 912, 92, 84), "#5c7f8e", 1.5))
    o.append(P(rect(34, 906, 104, 8), WOOD, 1.2))
    o.append(L("M 63 912 v 84 M 86 912 v 84 M 109 912 v 84", 1, CREAM))
    o.append(P("M -20 830 L 372 830 L 352 872 L -20 872 Z", TERRA))
    for k in range(-20, 372, 18):
        o.append(L(f"M {k} 872 q 9 -10 18 0", 1.1, op=.7))
    o.append(L("M -20 846 L 362 846", 1, op=.5))
    o.append(P(rect(326, 872, 16, 318), WOOD, 1.5))
    # a tulsi planter
    o.append(P("M 210 940 L 214 1006 L 252 1006 L 256 940 Z", TERRA_L, 1.4))
    o.append(P(rect(206, 932, 54, 10), CREAM, 1.2))
    o.append(bush(233, 934, 44, 46, 91, flower=None, green=G1))
    return "".join(o)


def kitchen():
    """The mother at her stove; steam rises and becomes a small heart."""
    m = woman(176, 1190, 1.12, MARIGOLD, MAROON, G1, SKIN,
              arms=([(-23, -238), (-36, -202), (-12, -178)], [(23, -238), (44, -200), (30, -218)]))
    o = [m]
    o.append(P("M 30 1012 L 318 1012 L 318 1026 L 30 1026 Z", "#bba68a", 1.5))
    o.append(P(rect(36, 1026, 276, 160), "#d9c7a6", 1.5))
    o.append(W(rect(250, 1026, 62, 160), "#000", .07))
    o.append(L("M 36 1100 h 276", 1, op=.4))
    o.append(P(rect(150, 998, 110, 14), "#3d3a38", 1.3))
    o.append(P("M 168 960 L 172 998 L 238 998 L 242 960 Z", STEEL, 1.6))
    o.append(P(ell(205, 960, 37, 7), "#ececec", 1.4))
    o.append(W("M 222 962 L 238 962 L 236 996 L 226 996 Z", STEEL2, .6))
    o.append(L("M 205 940 L 220 966", 2.2))  # ladle
    o.append(P(ell(176 + 1.12 * 30, 1190 - 1.12 * 218, 6, 6.2), SKIN, 1.3))
    for k, (bx, c) in enumerate(((60, "#c4362f"), (80, "#d75a2b"), (100, "#c4362f"), (70, G2), (92, G2))):
        o.append(f'<circle cx="{bx}" cy="{1000 - (8 if k > 2 else 0)}" r="8" fill="{c}" stroke="{INK}" stroke-width="1"/>')
    o.append(P("M 48 1012 C 50 996 118 996 120 1012 Z", "#c7a26c", 1.3))
    o.append(P(rect(272, 994, 30, 18), STEEL, 1.2))
    o.append(P(rect(274, 980, 26, 14), STEEL, 1.1))
    steam = [L("M 196 946 C 180 920 214 900 196 872 C 184 852 204 836 214 822", 2, "#9c938c", .55),
             L("M 214 948 C 232 924 206 902 226 880 C 240 864 232 846 246 832", 2, "#9c938c", .5),
             L("M 182 950 C 166 930 186 912 172 892", 1.6, "#9c938c", .4),
             L("M 232 812 C 226 798 210 802 214 814 C 216 822 232 830 232 836 C 232 830 248 822 250 814 C 254 802 238 798 232 812 Z", 1.8, "#c96f4d", .7)]
    return "".join(o) + "".join(steam)


def packers():
    o = [P(rect(352, 1046, 300, 14), WOOD, 1.5), P(rect(364, 1060, 12, 128), WOOD2, 1.3), P(rect(628, 1060, 12, 128), WOOD2, 1.3)]
    o.append(woman(452, 1190, 1.1, MAGENTA, MARIGOLD, MARIGOLD, SKIN2,
                   arms=([(-23, -238), (-6, -200), (34, -194)], [(23, -238), (44, -212), (58, -192)]),
                   held=tiffin(46, -172, 1.05)))
    o.append(P(rect(352, 1046, 300, 14), WOOD, 1.5))
    o.append(P(rect(486, 1006, 96, 40), WOOD, 1.5))
    o.append(L("M 486 1026 h 96 M 518 1006 v 40 M 550 1006 v 40", 1.1, op=.6))
    for cx in (500, 522, 544, 566):
        o.append(P(f"M {cx - 8} 1006 Q {cx} 996 {cx + 8} 1006 Z", STEEL, 1.1))
    o.append(tiffin(376, 1046, 1.05))
    o.append(tiffin(404, 1046, .9, 2))
    o.append(P(ell(600, 1040, 22, 6), G2, 1.2))
    o.append(P(ell(600, 1036, 16, 4), "#f3e6c4", .9))
    o.append(P("M 600 1044 l 34 -4 l 2 6 l -34 4 Z", "#fffdf6", 1))
    o.append(woman(694, 1190, 1.08, PEACH, MAROON, PEACH, SKIN3, style="kurta", bottom="#3d4f8a", dupatta=TEAL, flowers=False,
                   arms=([(-23, -238), (-30, -196), (-6, -188)], [(23, -238), (30, -198), (6, -194)]),
                   held=f'<g transform="translate(-6 -200) rotate(-8)">{P(rect(-12, -10, 22, 30), "#2c2c2e", 1.3)}{W(rect(-9, -7, 16, 22), "#9ed0d8", .8)}</g>'))
    return "".join(o)


def front(y0, H):
    o = [P(rect(-10, y0, 1100, H - y0 + 10), "#ead9b8", 1.5)]
    o.append(L(f"M -10 {y0 + 46} H 1090", 1, op=.35))
    for k in range(0, 1100, 120):
        o.append(L(f"M {k} {y0} l -14 46 M {k + 60} {y0 + 46} l -10 40", 1, op=.3))
    return "".join(o)


DEFS = f'''<defs>
  <linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{WATER}"/><stop offset="1" stop-color="{WATER2}"/></linearGradient>
  <radialGradient id="sun"><stop offset="0" stop-color="#f8d79a" stop-opacity=".85"/><stop offset="1" stop-color="#f8d79a" stop-opacity="0"/></radialGradient>
  <filter id="hand"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.2"/></filter>
  <filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="11"/>
    <feColorMatrix values="0 0 0 0 .45  0 0 0 0 .36  0 0 0 0 .25  0 0 0 .07 0"/></filter>
  <filter id="mottle" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".011 .016" numOctaves="3" seed="21"/>
    <feColorMatrix values="0 0 0 0 .5  0 0 0 0 .4  0 0 0 0 .3  0 0 0 .1 -.02"/></filter>
  <filter id="bloom" x="-50%" y="-50%" width="200%" height="200%"><feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="3" seed="8" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="26"/><feGaussianBlur stdDeviation="1.2"/></filter>
</defs>'''


def build(H):
    sky = H - 1350
    T = 50 + sky * .46  # sky above the scene
    scene = (far_bank() + river() + lane() + veranda() + railing(1150) + front(1150, H - T) + kolam(176, 1246, 46)
             + kitchen() + packers() + scooter_rider(902, 1190, 1.16)
             )
    if sky:
        flowers = (PINK, MARIGOLD, "#fffdf6")
        scene += "".join(bush(cx, H - T + 40, 220, 210 + 40 * (k % 2), 220 + k, flower=flowers[k % 3]) for k, cx in enumerate(range(-30, 1150, 140)))
    else:
        scene += bush(40, 1370, 200, 110, 201) + bush(1060, 1370, 210, 120, 202, flower="#fffdf6")
    ty = 128 + (T - 50) * .8
    text = f'''
  <text x="540" y="{f(ty)}" text-anchor="middle" font-family="Georgia, serif" font-size="74" fill="{INK}">Something is <tspan font-style="italic" fill="{TERRA}">cooking</tspan></text>
  <text x="540" y="{f(ty + 60)}" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="31" fill="#6d5f55">can you guess what?</text>
  <path d="M 380 {f(ty + 116)} h 70 M 630 {f(ty + 116)} h 70" stroke="{TERRA}" stroke-width="1.6"/>
  <text x="540" y="{f(ty + 126)}" text-anchor="middle" font-family="Georgia, serif" font-size="30" letter-spacing="8" fill="{TERRA}">2027</text>
  <text x="540" y="{f(ty + 164)}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="17" letter-spacing="6" fill="#7a6b60">MORE CLUES SOON</text>'''
    birds = "".join(L(f"M {x} {y} q 6 -6 12 0 q 6 -6 12 0", 1.4, op=.6) for x, y in ((140, 300 + T), (176, 284 + T), (900, 250 + T * .9), (930, 268 + T * .9)))
    svg = f'''<svg viewBox="0 0 1080 {H}" width="1080" height="{H}" xmlns="http://www.w3.org/2000/svg">{DEFS}
  <rect width="1080" height="{H}" fill="{PAPER}"/>
  <circle cx="860" cy="{f(330 + T)}" r="150" fill="url(#sun)"/>
  {text}{birds}
  <g filter="url(#hand)" transform="translate(0 {f(T)})">{scene}</g>
  <rect width="1080" height="{H}" filter="url(#mottle)" style="mix-blend-mode:multiply"/>
  <rect width="1080" height="{H}" filter="url(#grain)" style="mix-blend-mode:multiply"/>
</svg>'''
    for name in ("water", "sun", "hand", "grain", "mottle", "bloom"):
        svg = svg.replace(f'id="{name}"', f'id="{name}{H}"').replace(f"url(#{name})", f"url(#{name}{H})")
    return svg


html = f'''<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;background:#fff}} .p{{display:none}}</style></head><body>
<div class="p" data-h="1350">{build(1350)}</div><div class="p" data-h="1920">{build(1920)}</div>
<script>const want = location.hash === "#story" ? "1920" : "1350";
for (const d of document.querySelectorAll(".p")) if (d.dataset.h === want) {{ d.style.display = "block"; d.id = "poster"; }}</script>
</body></html>'''
pathlib.Path(__file__).with_name("riverside.html").write_text(html, encoding="utf-8")
print("wrote riverside.html")
