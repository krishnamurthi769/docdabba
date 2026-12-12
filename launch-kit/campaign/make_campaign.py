"""Teaser campaign: four insight-led posters (1080 x 1350), no brand name or logo. See CREATIVE-BRIEF.md.
Hero images are in art/ (generated, no text); every word is set here. Writes campaign.html; shoot_campaign.py makes the PNGs."""
import pathlib

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ART = HERE / "art"

INK, CREAM, PAPER = "#1f1a17", "#fbf3df", "#fffaf0"
TERRA, TEAL, GOLD, SAGE = "#b84a27", "#0e4b45", "#f2ae1c", "#3d6b59"
SANS = "font-family=\"'Jakarta', 'Segoe UI', Arial, sans-serif\""
HAND = "font-family=\"'Ink Free', 'Segoe Print', cursive\""
MONO = "font-family=\"Consolas, 'Courier New', monospace\""
W, H = 1080, 1350


def backdrop(name):
    """The flat studio colour of a photo, read from its top corners."""
    im = Image.open(ART / name).convert("RGB")
    px = [im.getpixel((x, y)) for x in (20, 60, im.width - 60, im.width - 20) for y in (20, 80, 160)]
    return "#%02x%02x%02x" % tuple(sum(p[i] for p in px) // len(px) for i in range(3))


def kicker(fill=INK):
    return f'<text x="64" y="76" {SANS} font-weight="800" font-size="19" letter-spacing="5" fill="{fill}" opacity=".75">RECOVERY MEALS &#183; COMING 2027</text>'


def headline(lines, x, y, size, gap=1.0, anchor="start"):
    out = []
    for i, (text, fill) in enumerate(lines):
        out.append(f'<text x="{x}" y="{y + i * size * gap:.0f}" text-anchor="{anchor}" {SANS} font-weight="800" font-size="{size}" '
                   f'letter-spacing="{-size * .035:.1f}" fill="{fill}">{text}</text>')
    return "".join(out)


def stamp(cx, cy, r, lines, rot=-10, size=28):
    """The gold round stamp that carries every poster's twist."""
    n = len(lines)
    top = cy - (n - 1) * size * .6
    text = "".join(f'<text x="{cx}" y="{top + i * size * 1.2 + size * .35:.0f}" text-anchor="middle" {SANS} font-weight="800" '
                   f'font-size="{size}" letter-spacing="-.5" fill="{INK}">{t}</text>' for i, t in enumerate(lines))
    return (f'<g transform="rotate({rot} {cx} {cy})"><circle cx="{cx + 6}" cy="{cy + 7}" r="{r}" fill="{INK}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r - 12}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="5 6"/>{text}</g>')


def note(x, y, lines, size=40, fill=INK, rot=-4, anchor="middle"):
    return "".join(f'<text transform="translate({x} {y + i * size * 1.05:.0f}) rotate({rot})" text-anchor="{anchor}" {HAND} '
                   f'font-size="{size}" fill="{fill}">{t}</text>' for i, t in enumerate(lines))


def arrow(d, color=INK, w=4):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" marker-end="url(#tip{color[1:]})"/>')


def photo(name, x, y, s, sid):
    im = Image.open(ART / name)
    w, h = im.width * s, im.height * s
    return (f'<mask id="m{sid}"><rect x="{x + 50}" y="{y + 50}" width="{w - 100}" height="{h + 200}" fill="#fff" filter="url(#feather)"/></mask>'
            f'<image href="art/{name}" x="{x}" y="{y}" width="{w:.0f}" height="{h:.0f}" mask="url(#m{sid})"/>')


def svg(sid, bg, body):
    defs = ('<defs><filter id="feather" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="28"/></filter>'
            + "".join(f'<marker id="tip{c[1:]}" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
                      f'<path d="M 0 0 L 10 5 L 0 10" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></marker>'
                      for c in (INK, CREAM)) +
            '<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4"/><feColorMatrix type="saturate" values="0"/>'
            '<feComponentTransfer><feFuncA type="table" tableValues="0 .35"/></feComponentTransfer></filter></defs>')
    inner = (f'{defs}<rect width="{W}" height="{H}" fill="{bg}"/>{body}'
             f'<rect width="{W}" height="{H}" filter="url(#grain)" opacity=".25" style="mix-blend-mode:multiply"/>')
    # every poster gets its own ids: a poster hidden while another renders must not own the shared ones
    for name in ("tip", "feather", "grain"):
        inner = inner.replace(f'id="{name}', f'id="{sid}{name}').replace(f'url(#{name}', f'url(#{sid}{name}')
    return f'<svg id="{sid}" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{inner}</svg>'


# 1. Everyone's a dietitian now. ----------------------------------------------------------------------------------
def notification(y, icon, icon_fill, who, msg, card=PAPER, ink=INK):
    return (f'<rect x="36" y="{y}" width="528" height="98" rx="22" fill="{card}" stroke="{INK}" stroke-width="2.5"/>'
            f'<rect x="56" y="{y + 22}" width="54" height="54" rx="14" fill="{icon_fill}"/>'
            f'<text x="83" y="{y + 59}" text-anchor="middle" {SANS} font-weight="800" font-size="26" fill="{CREAM}">{icon}</text>'
            f'<text x="128" y="{y + 40}" {SANS} font-weight="800" font-size="21" fill="{ink}">{who}</text>'
            f'<text x="128" y="{y + 72}" {SANS} font-weight="500" font-size="20" fill="{ink}">{msg}</text>')


def poster_advice():
    cards = [("F", TEAL, "Family Group", "147 new messages"),
             ("D", TERRA, "Doddamma", "Papaya leaf juice. Thrice a day!!"),
             ("C", SAGE, "Chikkappa", "No rice. Only chapati. Trust me."),
             ("N", "#7a5c99", "Neighbour aunty", "Pure ghee heals everything."),
             ("R", "#5b6b7a", "Cousin (forwarded)", "10 foods doctors won't tell you")]
    screen = "".join(notification(236 + i * 106, *c) for i, c in enumerate(cards))
    screen += notification(236 + 5 * 106 + 16, "&#10003;", TEAL, "Your dabba is at the door", "Checked by a Registered Dietitian.", GOLD)
    phone = (f'<g transform="translate(250 382) rotate(-6 300 500)">'
             f'<rect x="10" y="14" width="600" height="1060" rx="78" fill="{INK}" opacity=".35"/>'
             f'<rect x="0" y="0" width="600" height="1060" rx="78" fill="{INK}"/>'
             f'<rect x="16" y="16" width="568" height="1028" rx="64" fill="{TEAL}"/>'
             f'<rect x="240" y="34" width="120" height="30" rx="15" fill="{INK}"/>'
             f'<text x="300" y="158" text-anchor="middle" {SANS} font-weight="700" font-size="92" fill="{CREAM}">8:00</text>'
             f'<text x="300" y="200" text-anchor="middle" {SANS} font-weight="600" font-size="22" fill="{CREAM}" opacity=".8">Day 3 at home</text>'
             f'{screen}</g>')
    body = (kicker(CREAM) + headline([("Everyone&#8217;s a", CREAM), ("dietitian now.", CREAM)], 60, 190, 104, .98)
            + phone + stamp(905, 452, 118, ["We actually", "have one."], 12, 30)
            + note(146, 760, ["the family", "group has", "opinions"], 38, CREAM, -8)
            + arrow("M 180 870 Q 215 930 285 925", CREAM))
    return svg("p1", TERRA, body)


# 2. Finally, a bill that agrees with your doctor. ----------------------------------------------------------------
def poster_bill():
    def row(y, left, right, bold=False):
        dots = "." * (27 - len(left) - len(right))
        wt = "700" if bold else "400"
        return f'<text x="44" y="{y}" {MONO} font-size="24" font-weight="{wt}" fill="{INK}" xml:space="preserve">{left} {dots} {right}</text>'

    def rule(y):
        return f'<path d="M 40 {y} H 500" stroke="{INK}" stroke-width="2" stroke-dasharray="8 7"/>'

    zig = " ".join(f"L {540 - k * 20} {872 + (12 if k % 2 else 0)}" for k in range(1, 28))
    receipt = (f'<g transform="translate(476 430) rotate(-2.5 270 440)">'
               f'<path d="M 8 8 H 548 V 880 L 8 880 Z" fill="{INK}" opacity=".3"/>'
               f'<path d="M 0 0 H 540 V 872 {zig} Z" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
               f'<text x="270" y="64" text-anchor="middle" {MONO} font-size="32" font-weight="700" fill="{INK}">TODAY&#8217;S DABBA</text>'
               f'<text x="270" y="100" text-anchor="middle" {MONO} font-size="21" fill="{INK}">Day 3 at home &#183; Bed 1 (the sofa)</text>'
               + rule(126) + row(170, "Moong dal", "1") + row(210, "Soft rice", "1") + row(250, "Steamed veg", "1") + row(290, "Curd", "1")
               + rule(320) + row(364, "Oil", "0 g", True) + row(404, "Spice", "0", True) + row(444, "Home taste", "100%", True)
               + rule(474)
               + f'<text x="44" y="518" {MONO} font-size="22" fill="{INK}">Checked by: Registered Dietitian</text>'
               + f'<text x="44" y="556" {MONO} font-size="22" fill="{INK}">At the door: 8 AM &amp; 7 PM</text>'
               + f'<text x="44" y="594" {MONO} font-size="22" fill="{INK}">Made from: your prescription</text>'
               + rule(624)
               + f'<text x="270" y="680" text-anchor="middle" {MONO} font-size="26" font-weight="700" fill="{INK}">GET WELL SOON :)</text>'
               + f'<g transform="rotate(-14 360 780)"><circle cx="360" cy="780" r="70" fill="none" stroke="{TEAL}" stroke-width="6"/>'
               f'<circle cx="360" cy="780" r="58" fill="none" stroke="{TEAL}" stroke-width="2"/>'
               f'<text x="360" y="770" text-anchor="middle" {SANS} font-weight="800" font-size="17" letter-spacing="1" fill="{TEAL}">DIETITIAN</text>'
               f'<text x="360" y="800" text-anchor="middle" {SANS} font-weight="800" font-size="17" letter-spacing="1" fill="{TEAL}">CHECKED &#10003;</text></g>'
               + "</g>")
    tiffin = f'<image href="art/tiffin.png" x="-120" y="760" width="590" height="590" transform="rotate(-10 175 1055)"/>'
    body = (kicker() + headline([("Finally,", INK), ("a bill that agrees", INK), ("with your doctor.", TERRA)], 60, 182, 84, 1.04)
            + receipt + tiffin + note(230, 640, ["zero oil.", "zero spice.", "zero drama."], 40, INK, -6))
    return svg("p2", GOLD, body)


# 3. Khichdi. Again? -------------------------------------------------------------------------------------------------
def poster_khichdi():
    bg = backdrop("grandpa.jpg")
    body = (photo("grandpa.jpg", 160, -2, .66, "g") + kicker()
            + headline([("Khichdi.", INK), ("Again?", TERRA)], 56, 205, 150, .95)
            + stamp(888, 560, 140, ["A new menu", "every day.", "All within", "doctor&#8217;s advice."], 9, 25)
            + note(170, 580, ["day 9.", "he&#8217;s done."], 42, INK, -6)
            + arrow("M 250 640 Q 330 650 392 610"))
    return svg("p3", bg, body)


# 4. Amma's been on duty for 10 days straight. ----------------------------------------------------------------------------
def poster_amma():
    bg = backdrop("amma.jpg")
    ribbon = (f'<g transform="rotate(-3 540 1262)"><rect x="-20" y="1222" width="1120" height="84" fill="{INK}" transform="translate(6 7)"/>'
              f'<rect x="-20" y="1222" width="1120" height="84" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>'
              f'<text x="540" y="1277" text-anchor="middle" {SANS} font-weight="800" font-size="36" letter-spacing="-.8" fill="{INK}">'
              f'Let her rest. We&#8217;ll cook what the doctor said.</text></g>')
    body = (photo("amma.jpg", 160, -2, .66, "a") + kicker()
            + headline([("Amma&#8217;s been on", INK), ("duty for 10 days", INK), ("straight.", TERRA)], 58, 182, 92, 1.0)
            + note(735, 470, ["z"], 46, INK, -10) + note(775, 428, ["Z"], 62, INK, -10) + note(830, 376, ["Z"], 84, INK, -10)
            + note(985, 1030, ["2 menus", "a day."], 38, INK, -6)
            + arrow("M 960 1110 Q 900 1190 760 1185")
            + ribbon)
    return svg("p4", bg, body)


html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Teaser campaign</title>
<style>@font-face {{ font-family: 'Jakarta'; src: url('jakarta-latin.woff2') format('woff2'); font-weight: 200 800; }}
body {{ margin: 0; }} svg {{ display: block; }}</style></head><body>
{poster_advice()}{poster_bill()}{poster_khichdi()}{poster_amma()}
<script>document.fonts.ready.then(() => document.body.dataset.ready = '1');</script></body></html>"""
(HERE / "campaign.html").write_text(html, encoding="utf-8")
print("wrote campaign.html")
