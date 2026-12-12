"""2027 teaser in Madhubani style (English words; "mother" in Indian scripts only as a faint background): one mother, one pot, the steam becomes a heart and a vine
that leads to a village of homes. Writes poster.html (post 1080x1350; #story 1080x1920)."""
import math
import pathlib

PAPER, BLACK, RED, YELLOW, GREEN, PINK, INDIGO, ORANGE, SKIN = "#f3e3c3", "#1b1410", "#c8202a", "#f5b700", "#2f8f3a", "#e5528f", "#2b3f8c", "#ee7a1a", "#f4c08a"
O = f'stroke="{BLACK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"'

DEFS = f'''<defs>
  <filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="7"/>
    <feColorMatrix values="0 0 0 0 .42  0 0 0 0 .3  0 0 0 0 .16  0 0 0 .11 0"/></filter>
  <filter id="hand"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2"/></filter>
  <pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="{BLACK}" stroke-width="1.6"/></pattern>
  <pattern id="cross" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0 V9 M0 0 H9" stroke="{BLACK}" stroke-width="1.3" fill="none"/></pattern>
  <pattern id="buti" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="3.2" fill="{YELLOW}"/><circle cx="22" cy="22" r="3.2" fill="{YELLOW}"/><circle cx="22" cy="7" r="1.6" fill="{BLACK}"/><circle cx="7" cy="22" r="1.6" fill="{BLACK}"/></pattern>
  <pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="2" fill="{BLACK}"/></pattern>
  <pattern id="scallop" width="44" height="44" patternUnits="userSpaceOnUse"><rect width="44" height="44" fill="{YELLOW}"/>
    <path d="M0 44 A 22 22 0 0 1 44 44 Z" fill="{RED}" stroke="{BLACK}" stroke-width="2.5"/><path d="M8 44 A 14 14 0 0 1 36 44" fill="none" stroke="{BLACK}" stroke-width="2"/>
    <circle cx="22" cy="10" r="4" fill="{GREEN}" stroke="{BLACK}" stroke-width="2"/></pattern>
  <pattern id="zig" width="28" height="22" patternUnits="userSpaceOnUse"><rect width="28" height="22" fill="{PAPER}"/><path d="M0 22 L 14 2 L 28 22 Z" fill="{RED}" stroke="{BLACK}" stroke-width="2"/><circle cx="14" cy="16" r="2.4" fill="{YELLOW}"/></pattern>
  <pattern id="amma" width="460" height="180" patternUnits="userSpaceOnUse" patternTransform="rotate(-10)"><text x="20" y="62" font-family="Nirmala UI, sans-serif" font-weight="700" font-size="50" fill="#8a5a2b" fill-opacity=".06">माँ</text><text x="150" y="62" font-family="Nirmala UI, sans-serif" font-weight="700" font-size="50" fill="#8a5a2b" fill-opacity=".085">ಅಮ್ಮ</text><text x="300" y="62" font-family="Nirmala UI, sans-serif" font-weight="700" font-size="50" fill="#8a5a2b" fill-opacity=".085">அம்மா</text><text x="70" y="150" font-family="Nirmala UI, sans-serif" font-weight="700" font-size="50" fill="#8a5a2b" fill-opacity=".085">అమ్మ</text><text x="230" y="150" font-family="Nirmala UI, sans-serif" font-weight="700" font-size="50" fill="#8a5a2b" fill-opacity=".085">মা</text><text x="320" y="150" font-family="Nirmala UI, sans-serif" font-weight="700" font-size="50" fill="#8a5a2b" fill-opacity=".085">അമ്മ</text></pattern>
</defs>'''


def flower(x, y, r, c=PINK, n=6):
    pet = "".join(f'<ellipse cx="0" cy="{-r}" rx="{r * .48:.1f}" ry="{r * .8:.1f}" fill="{c}" {O} stroke-width="2.5" transform="rotate({i * 360 / n})"/>' for i in range(n))
    return f'<g transform="translate({x} {y})">{pet}<circle r="{r * .42:.1f}" fill="{YELLOW}" {O} stroke-width="2.5"/><circle r="{r * .14:.1f}" fill="{BLACK}"/></g>'


def leaf(x, y, ang, s=1, c=GREEN):
    return (f'<g transform="translate({x} {y}) rotate({ang}) scale({s})"><path d="M0 0 Q 14 -12 32 0 Q 14 12 0 0 Z" fill="{c}" {O} stroke-width="2.5"/>'
            f'<path d="M3 0 H 28" stroke="{BLACK}" stroke-width="1.6"/></g>')


def fish(x, y, ang, s=1, body=ORANGE):
    return f'''<g transform="translate({x} {y}) rotate({ang}) scale({s})">
  <path d="M-60 0 C -30 -34, 30 -34, 52 0 C 30 34, -30 34, -60 0 Z" fill="{body}" {O}/>
  <path d="M52 0 L 82 -24 L 74 0 L 82 24 Z" fill="{RED}" {O}/>
  <path d="M-20 -26 C -26 -8 -26 8 -20 26" fill="none" {O} stroke-width="3"/>
  <path d="M-16 -22 C 4 -22, 30 -12, 44 0 C 30 12, 4 22, -16 22" fill="url(#cross)" stroke="none"/>
  <circle cx="-38" cy="-6" r="9" fill="#fff" {O} stroke-width="3"/><circle cx="-36" cy="-6" r="4" fill="{BLACK}"/>
</g>'''


def sun(x, y, r):
    rays = "".join(f'<path d="M{-r * .22:.1f} {-r * .96:.1f} L 0 {-r * 1.42:.1f} L {r * .22:.1f} {-r * .96:.1f} Z" fill="{RED if i % 2 else YELLOW}" {O} stroke-width="2.5" transform="rotate({i * 22.5})"/>' for i in range(16))
    return f'''<g transform="translate({x} {y})">{rays}<circle r="{r}" fill="{YELLOW}" {O}/><circle r="{r * .8:.1f}" fill="none" stroke="{RED}" stroke-width="5" stroke-dasharray="3 7"/>
  <path d="M{-r * .45:.1f} {-r * .12:.1f} q {r * .16:.1f} {-r * .16:.1f} {r * .3:.1f} 0 M {r * .15:.1f} {-r * .12:.1f} q {r * .16:.1f} {-r * .16:.1f} {r * .3:.1f} 0" fill="none" {O} stroke-width="3.5"/>
  <circle cx="{-r * .3:.1f}" cy="{-r * .06:.1f}" r="4" fill="{BLACK}"/><circle cx="{r * .3:.1f}" cy="{-r * .06:.1f}" r="4" fill="{BLACK}"/>
  <path d="M{-r * .28:.1f} {r * .3:.1f} q {r * .28:.1f} {r * .22:.1f} {r * .56:.1f} 0" fill="{RED}" {O} stroke-width="3"/>
  <circle cx="0" cy="{-r * .45:.1f}" r="5" fill="{RED}" {O} stroke-width="2"/></g>'''


def bird(x, y, s=1, flip=False, c=GREEN):
    f = -s if flip else s
    return f'''<g transform="translate({x} {y}) scale({f} {s})">
  <path d="M-30 6 C -20 -22, 18 -26, 30 -6 C 22 14, -6 22, -30 6 Z" fill="{c}" {O} stroke-width="3"/>
  <path d="M-8 -6 C 0 -18, 14 -16, 18 -4 C 8 2, -2 4, -8 -6 Z" fill="url(#hatch)" {O} stroke-width="2"/>
  <path d="M-30 6 L -52 18 L -46 2 Z" fill="{RED}" {O} stroke-width="2.5"/>
  <circle cx="30" cy="-12" r="12" fill="{c}" {O} stroke-width="3"/><circle cx="33" cy="-14" r="3.2" fill="{BLACK}"/>
  <path d="M41 -12 L 52 -6 L 40 -4 Z" fill="{RED}" {O} stroke-width="2"/></g>'''


def hut(x, y, w, h, wall, roof):
    return f'''<g>
  <rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{wall}" {O}/>
  <rect x="{x + 6}" y="{y - h + 6}" width="{w - 12}" height="{h - 12}" fill="none" stroke="{BLACK}" stroke-width="1.6" stroke-dasharray="1 5"/>
  <path d="M{x - 14} {y - h} L {x + w / 2} {y - h - w * .55} L {x + w + 14} {y - h} Z" fill="{roof}" {O}/>
  <path d="M{x - 2} {y - h - 4} L {x + w / 2} {y - h - w * .5} L {x + w + 2} {y - h - 4} Z" fill="url(#hatch)"/>
  <path d="M{x + w / 2 - 14} {y} V {y - 34} A 14 14 0 0 1 {x + w / 2 + 14} {y - 34} V {y} Z" fill="{BLACK}"/>
  <circle cx="{x + w / 2}" cy="{y - h - w * .3}" r="6" fill="{YELLOW}" {O} stroke-width="2"/></g>'''


def walker(x, y, sari, s=1):
    """A woman walking right with a stack of tiffins on her head."""
    return f'''<g transform="translate({x} {y}) scale({s})">
  <path d="M-4 -46 L -26 0 L 22 0 L 8 -46 Z" fill="{sari}" {O} stroke-width="3"/>
  <path d="M-2 -40 L -16 -4 M 6 -40 L 10 -4" stroke="{BLACK}" stroke-width="1.6"/>
  <path d="M-8 -78 L -6 -44 L 12 -44 L 10 -78 Q 2 -84 -8 -78 Z" fill="{sari}" {O} stroke-width="3"/>
  <path d="M-8 -78 L 10 -60" stroke="{YELLOW}" stroke-width="4"/>
  <circle cx="2" cy="-92" r="11" fill="{SKIN}" {O} stroke-width="3"/><path d="M-9 -92 Q -10 -104 2 -104 Q -6 -96 -2 -86 Z" fill="{BLACK}"/>
  <circle cx="6" cy="-94" r="2" fill="{BLACK}"/><path d="M12 -92 L 16 -88 L 12 -86" fill="none" stroke="{BLACK}" stroke-width="2"/>
  <path d="M8 -74 L 22 -96 L 14 -108" fill="none" stroke="{SKIN}" stroke-width="5" stroke-linecap="round"/>
  <path d="M8 -74 L 22 -96 L 14 -108" fill="none" stroke="{BLACK}" stroke-width="1.2" stroke-linecap="round"/>
  <g {O} stroke-width="2.5"><rect x="-10" y="-112" width="26" height="9" rx="3" fill="#d6d9dc"/><rect x="-10" y="-121" width="26" height="9" rx="3" fill="#d6d9dc"/><rect x="-10" y="-130" width="26" height="9" rx="3" fill="#d6d9dc"/></g>
  <path d="M-4 -130 V -138 H 10 V -130" fill="none" {O} stroke-width="2.5"/>
  <path d="M-14 0 L -18 6 M 12 0 L 18 6" stroke="{BLACK}" stroke-width="3"/></g>'''


def sitter(x, y, cloth, s=1, flip=False):
    f = -s if flip else s
    return f'''<g transform="translate({x} {y}) scale({f} {s})">
  <path d="M-30 0 Q -30 -22 0 -22 Q 30 -22 30 0 Z" fill="{cloth}" {O} stroke-width="3"/>
  <path d="M-10 -22 L -8 -58 Q 2 -64 12 -58 L 14 -22 Z" fill="{cloth}" {O} stroke-width="3"/>
  <circle cx="2" cy="-72" r="11" fill="{SKIN}" {O} stroke-width="3"/><path d="M-9 -72 Q -10 -84 2 -84 Q -6 -76 -3 -66 Z" fill="{BLACK}"/>
  <circle cx="6" cy="-74" r="2" fill="{BLACK}"/><path d="M8 -64 Q 12 -62 14 -64" stroke="{BLACK}" stroke-width="2" fill="none"/>
  <path d="M10 -50 L 22 -40 L 14 -64" fill="none" stroke="{SKIN}" stroke-width="5" stroke-linecap="round"/>
  <path d="M10 -50 L 22 -40 L 14 -64" fill="none" stroke="{BLACK}" stroke-width="1.2"/></g>'''


def banana(x, y, w=46):
    return (f'<g><path d="M{x - w} {y} Q {x} {y - 14} {x + w} {y - 2} Q {x} {y + 12} {x - w} {y} Z" fill="{GREEN}" {O} stroke-width="2.5"/>'
            f'<circle cx="{x - 12}" cy="{y - 3}" r="6" fill="#fff" {O} stroke-width="2"/><circle cx="{x + 6}" cy="{y - 3}" r="5" fill="{YELLOW}" {O} stroke-width="2"/><circle cx="{x + 20}" cy="{y - 2}" r="4" fill="{ORANGE}" {O} stroke-width="2"/></g>')


# ---- the mother (local coordinates: centre of her head at 0,0) ---------------------------------------
mother = f'''
  <path d="M30 -112 C -46 -146, -138 -84, -136 22 C -136 130, -150 320, -176 600 L -40 600 C -60 400, -60 220, -34 120 Z" fill="{YELLOW}" {O}/>
  <path d="M30 -112 C -46 -146, -138 -84, -136 22 C -136 130, -150 320, -176 600" fill="none" stroke="{RED}" stroke-width="16"/>
  <path d="M30 -112 C -46 -146, -138 -84, -136 22 C -136 130, -150 320, -176 600" fill="none" stroke="{BLACK}" stroke-width="2" stroke-dasharray="2 9" transform="translate(8 6)"/>
  <path d="M-110 0 C -112 120, -118 300, -136 600 L -70 600 C -84 400, -80 200, -60 90 Z" fill="url(#hatch)"/>
  <path d="M-104 140 C -40 110, 60 108, 130 140 C 172 262, 192 420, 204 600 L -150 600 C -140 420, -132 262, -104 140 Z" fill="{RED}" {O}/>
  <path d="M-104 140 C -40 110, 60 108, 130 140 C 172 262, 192 420, 204 600 L -150 600 C -140 420, -132 262, -104 140 Z" fill="url(#buti)"/>
  <path d="M-62 132 C 0 118, 80 120, 122 138 L 112 196 C 42 180, -20 182, -72 200 Z" fill="{GREEN}" {O}/>
  <path d="M-66 168 C -10 152, 60 150, 116 166" fill="none" stroke="{YELLOW}" stroke-width="4" stroke-dasharray="1 8"/>
  <path d="M92 130 L 146 152 L -118 500 L -160 456 Z" fill="{YELLOW}" {O}/>
  <path d="M104 146 L 130 156 L -120 482 L -138 462 Z" fill="url(#cross)"/>
  <path d="M86 132 L -160 452 M 152 154 L -112 502" stroke="{RED}" stroke-width="7"/>
  <path d="M-6 58 L -6 126 L 44 126 L 40 70 Z" fill="{SKIN}" {O}/>
  <path d="M-8 108 Q 20 140 46 106" fill="none" stroke="{YELLOW}" stroke-width="7"/><path d="M-8 108 Q 20 140 46 106" fill="none" stroke="{BLACK}" stroke-width="1.5"/>
  <path d="M-4 118 Q 20 160 48 116" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="1 6"/><circle cx="21" cy="146" r="7" fill="{RED}" {O} stroke-width="2.5"/>
  <path d="M26 -98 C -30 -114, -98 -64, -94 12 C -92 52, -72 82, -40 92 C -34 40, -24 -20, 8 -64 Z" fill="{BLACK}"/>
  <path d="M8 -94 C 42 -98, 62 -76, 66 -50 C 68 -38, 76 -18, 90 2 L 74 10 C 78 16, 78 22, 72 26 C 78 30, 76 38, 68 42 C 68 58, 60 72, 42 76 C 22 80, 0 74, -14 62 C -30 40, -30 -40, 8 -94 Z" fill="{SKIN}" {O}/>
  <path d="M8 -94 C -8 -82, -22 -52, -20 -22 C -38 -42, -38 -82, 8 -94 Z" fill="{BLACK}"/>
  <ellipse cx="-12" cy="10" rx="10" ry="17" fill="{SKIN}" {O} stroke-width="3"/><path d="M-14 2 q 5 8 0 16" fill="none" stroke="{BLACK}" stroke-width="2"/>
  <path d="M-22 34 Q -12 22 -2 34 L -2 42 L -22 42 Z" fill="{YELLOW}" {O} stroke-width="2.5"/>
  <g fill="{RED}" {O} stroke-width="1.5"><circle cx="-20" cy="48" r="3.5"/><circle cx="-12" cy="50" r="3.5"/><circle cx="-4" cy="48" r="3.5"/></g>
  <path d="M14 -48 Q 40 -66 66 -46" fill="none" {O} stroke-width="5"/>
  <path d="M12 -24 Q 38 -48 68 -26 Q 40 -2 12 -24 Z" fill="#fff" {O}/>
  <path d="M68 -26 L 80 -32" {O} stroke-width="3.5"/>
  <circle cx="44" cy="-25" r="10" fill="{BLACK}"/><circle cx="47" cy="-28" r="2.8" fill="#fff"/>
  <g {O} stroke-width="2"><path d="M20 -33 l -4 -6"/><path d="M30 -38 l -2 -7"/><path d="M41 -40 l 0 -7"/><path d="M52 -39 l 2 -7"/><path d="M62 -34 l 4 -6"/></g>
  <circle cx="58" cy="-64" r="6.5" fill="{RED}" {O} stroke-width="2"/>
  <path d="M8 -94 L 34 -84" stroke="{YELLOW}" stroke-width="3"/><circle cx="36" cy="-80" r="7" fill="{RED}" stroke="{YELLOW}" stroke-width="3"/>
  <path d="M72 26 C 78 30, 76 38, 68 42 C 64 36, 64 30, 72 26 Z" fill="{RED}"/>
  <circle cx="70" cy="22" r="17" fill="none" stroke="{YELLOW}" stroke-width="4.5"/><circle cx="70" cy="22" r="17" fill="none" stroke="{BLACK}" stroke-width="1.2"/>
  <circle cx="70" cy="39" r="4" fill="#fff" {O} stroke-width="1.5"/>
  <path d="M86 22 C 60 -10, 10 -6, -6 0" fill="none" stroke="{YELLOW}" stroke-width="2" stroke-dasharray="2 4"/>
'''
pot = f'''
  <path d="M126 214 C 100 272, 130 344, 206 350 C 282 344, 312 272, 286 214 Z" fill="{ORANGE}" {O}/>
  <path d="M112 262 C 160 276, 252 276, 300 262" fill="none" {O} stroke-width="3"/>
  <path d="M118 296 C 170 312, 242 312, 294 296" fill="none" {O} stroke-width="3"/>
  <path d="M116 264 L 128 290 L 140 268 L 152 294 L 164 270 L 176 296 L 188 272 L 200 298 L 212 272 L 224 296 L 236 270 L 248 294 L 260 268 L 272 290 L 284 266 L 296 288" fill="none" stroke="{BLACK}" stroke-width="2.4"/>
  <g fill="{YELLOW}" {O} stroke-width="2">{"".join(f'<circle cx="{150 + i * 28}" cy="326" r="5"/>' for i in range(5))}</g>
  <ellipse cx="206" cy="212" rx="72" ry="16" fill="{RED}" {O}/><ellipse cx="206" cy="210" rx="56" ry="9" fill="{BLACK}"/>
  <path d="M146 234 C 170 244, 242 244, 266 234" fill="none" stroke="{YELLOW}" stroke-width="5" stroke-dasharray="1 9"/>
'''
hands = f'''
  <path d="M112 236 C 96 230, 92 246, 104 252 C 92 256, 96 270, 110 266 C 120 262, 126 248, 118 236 Z" fill="{SKIN}" {O} stroke-width="3"/>
  <circle cx="106" cy="250" r="2.5" fill="{RED}"/>
  <polyline points="128,168 156,300 214,352" fill="none" stroke="{BLACK}" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
  <polyline points="128,168 156,300 214,352" fill="none" stroke="{SKIN}" stroke-width="21" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="128" cy="168" r="18" fill="{GREEN}" {O}/>
  {"".join(f'<line x1="{156 + (214 - 156) * t - 7:.1f}" y1="{300 + (352 - 300) * t + 9:.1f}" x2="{156 + (214 - 156) * t + 7:.1f}" y2="{300 + (352 - 300) * t - 9:.1f}" stroke="{c}" stroke-width="4.5"/>' for t, c in [(.38, RED), (.48, GREEN), (.58, YELLOW), (.68, RED)])}
  <path d="M210 340 C 236 336, 254 346, 250 356 C 238 364, 214 364, 204 358 Z" fill="{SKIN}" {O} stroke-width="3"/>
  <g fill="{RED}"><circle cx="226" cy="352" r="2.4"/><circle cx="236" cy="350" r="2.4"/></g>
'''
steam = f'''
  <path d="M182 196 C 160 160, 204 140, 180 104 C 166 82, 188 70, 200 82" fill="none" {O} stroke-width="3.5"/>
  <path d="M206 192 C 196 160, 226 140, 210 112" fill="none" {O} stroke-width="3.5"/>
  <path d="M232 196 C 252 160, 210 146, 236 106 C 248 86, 228 72, 218 84" fill="none" {O} stroke-width="3.5"/>
  <path d="M212 80 C 150 40, 166 -22, 212 6 C 258 -22, 274 40, 212 80 Z" fill="{RED}" {O}/>
  <path d="M212 62 C 176 38, 186 4, 212 22 C 238 4, 248 38, 212 62 Z" fill="{YELLOW}" {O} stroke-width="2.5"/>
  <path d="M212 48 C 198 38, 202 26, 212 32 C 222 26, 226 38, 212 48 Z" fill="{RED}"/>
'''


def pond(y):
    """Twin fish around a lotus: fills the tall story format."""
    petals = "".join(f'<path d="M0 0 C -26 -30, -18 -74, 0 -92 C 18 -74, 26 -30, 0 0 Z" fill="{PINK if i % 2 else RED}" {O} stroke-width="3" transform="rotate({a})"/>' for i, a in enumerate((-64, -32, 0, 32, 64)))
    waves = "".join(f'<path d="M{x} {y + 96} q 22 -16 44 0 q 22 16 44 0" fill="none" stroke="{INDIGO}" stroke-width="4"/>' for x in range(150, 900, 110))
    return (f'<g filter="url(#hand)">{waves}{fish(330, y + 20, 0, .95, ORANGE)}{fish(750, y + 20, 180, .95, GREEN)}'
            f'<g transform="translate(540 {y + 60})">{petals}<circle r="16" fill="{YELLOW}" {O} stroke-width="3"/></g>'
            f'{leaf(440, y + 70, 160, 1.4)}{leaf(640, y + 70, 20, 1.4)}</g>')


def build(H):
    """The poster for height H (1350 post, 1920 story)."""
    extra = H - 1350
    top = 104 + extra * .2           # header sits lower on a story
    art = 250 + extra * .33          # top of the picture
    foot = 1138 + extra * .34
    my = art + 220                   # her head
    S = 1.1
    hx, hy = 400 + 212 * S, my + 40 * S   # the heart, in poster coordinates

    vine = f"M{hx + 60:.0f} {hy - 10:.0f} C {hx + 190:.0f} {hy - 60:.0f}, 900 {hy + 40:.0f}, 870 {art + 420:.0f} S 760 {art + 560:.0f}, 830 {art + 660:.0f} S 900 {art + 720:.0f}, 880 {art + 742:.0f}"
    leaves = "".join(leaf(x, y, a, .9, c) for x, y, a, c in [
        (hx + 120, hy - 40, -70, GREEN), (hx + 170, hy - 30, 40, GREEN), (900, art + 330, -20, GREEN), (842, art + 470, 200, GREEN),
        (790, art + 560, 160, GREEN), (858, art + 640, -30, GREEN), (896, art + 700, 20, GREEN)])
    vflowers = flower(886, art + 380, 15, PINK) + flower(790, art + 520, 13, ORANGE) + flower(870, art + 600, 13, PINK)

    border = f'''
  <rect x="22" y="22" width="1036" height="{H - 44}" fill="url(#scallop)" {O} stroke-width="5"/>
  <rect x="66" y="66" width="948" height="{H - 132}" fill="url(#zig)" {O}/>
  <rect x="90" y="90" width="900" height="{H - 180}" fill="{PAPER}" {O}/>
  <rect x="90" y="90" width="900" height="{H - 180}" filter="url(#paper)"/>
  <rect x="100" y="100" width="880" height="{H - 200}" fill="url(#amma)" style="mix-blend-mode:multiply"/>
  <rect x="100" y="100" width="880" height="{H - 200}" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="1 9" stroke-linecap="round"/>
  {"".join(flower(x, y, 15, RED) for x, y in [(44, 44), (1036, 44), (44, H - 44), (1036, H - 44)])}'''

    t = top - 10
    header = f'''
  <g filter="url(#hand)">
    <path d="M214 {t + 34} L 150 {t + 46} L 172 {t + 78} L 150 {t + 110} L 222 {t + 100} Z" fill="{RED}" {O}/>
    <path d="M866 {t + 34} L 930 {t + 46} L 908 {t + 78} L 930 {t + 110} L 858 {t + 100} Z" fill="{RED}" {O}/>
    <path d="M214 {t + 34} L 222 {t + 100} L 236 {t + 92} Z M866 {t + 34} L 858 {t + 100} L 844 {t + 92} Z" fill="#7d1219" {O} stroke-width="2.5"/>
    <path d="M222 {t + 22} Q 540 {t - 6} 858 {t + 22} L 858 {t + 100} Q 540 {t + 72} 222 {t + 100} Z" fill="{YELLOW}" {O}/>
    <path d="M236 {t + 32} Q 540 {t + 6} 844 {t + 32} M 236 {t + 90} Q 540 {t + 62} 844 {t + 90}" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="1 8" stroke-linecap="round"/>
    {bird(178, t + 18, .78, False, GREEN)}{bird(902, t + 18, .78, True, GREEN)}
  </g>
  <text x="540" y="{t + 80}" text-anchor="middle" font-family="Georgia, serif" font-weight="700" font-size="50" fill="{BLACK}">Something is <tspan fill="{RED}" font-style="italic">cooking</tspan></text>
  <text x="540" y="{t + 140}" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="27" fill="#6b4a2a">can you guess what?</text>
'''

    village_y = art + 870
    village = f'''
  <rect x="100" y="{art + 742}" width="880" height="16" fill="url(#zig)"/>
  <line x1="100" y1="{art + 742}" x2="980" y2="{art + 742}" stroke="{BLACK}" stroke-width="3"/><line x1="100" y1="{art + 758}" x2="980" y2="{art + 758}" stroke="{BLACK}" stroke-width="3"/>
  <rect x="100" y="{art + 758}" width="880" height="{village_y - art - 758 + 18}" fill="#f7d77a"/>
  <rect x="100" y="{art + 758}" width="880" height="{village_y - art - 758 + 18}" filter="url(#paper)"/>
  {hut(124, village_y, 86, 62, PINK, RED)}{hut(352, village_y, 92, 70, "#fff3dc", GREEN)}{hut(600, village_y, 86, 60, ORANGE, INDIGO)}{hut(860, village_y, 96, 74, "#fff3dc", RED)}
  {walker(262, village_y, GREEN, .9)}{walker(306, village_y, RED, .9)}{walker(512, village_y, INDIGO, .9)}
  {sitter(740, village_y, RED, .9)}{sitter(808, village_y, INDIGO, .85, True)}{banana(776, village_y + 2, 30)}
  <line x1="100" y1="{village_y + 18}" x2="980" y2="{village_y + 18}" stroke="{BLACK}" stroke-width="3"/>'''

    filler = (sun(872, art + 96, 52) + bird(732, art + 70, .8, False, GREEN) + bird(760, art + 250, .7, True, INDIGO)
              + fish(160, art + 610, -90, .62, ORANGE) + fish(150, art + 300, 90, .5, INDIGO)
              + flower(150, art + 470, 22, RED) + flower(140, art + 60, 18, PINK) + flower(250, art + 40, 12, ORANGE)
              + leaf(170, art + 120, 30, 1) + leaf(120, art + 160, -60, 1) + leaf(220, art + 700, -20, .9) + leaf(130, art + 710, 200, .9)
              + flower(620, art + 30, 12, RED) + leaf(560, art + 50, 10, .9) + leaf(650, art + 70, 150, .9))

    footer = f'''
  <g filter="url(#hand)">{fish(352, foot + 40, 0, .46, ORANGE)}{fish(728, foot + 40, 180, .46, GREEN)}</g>
  <text x="540" y="{foot + 66}" text-anchor="middle" font-family="Georgia, serif" font-weight="700" font-size="74" fill="{RED}" letter-spacing="4">2027</text>
  {pond(foot + 250) if extra else ""}
  <text x="540" y="{foot + 98}" text-anchor="middle" font-family="Segoe UI, sans-serif" font-weight="600" font-size="18" letter-spacing="7" fill="#6b4a2a">MORE CLUES SOON</text>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{H}" viewBox="0 0 1080 {H}">
{DEFS}
<rect width="1080" height="{H}" fill="{PAPER}"/>
{border}
<g filter="url(#hand)">
  {filler}
  <path d="{vine}" fill="none" {O} stroke-width="4.5"/>
  <path d="{vine}" fill="none" stroke="{RED}" stroke-width="9" stroke-dasharray="0 20" stroke-linecap="round" transform="translate(0 0)"/>
  {leaves}{vflowers}
  <g transform="translate(400 {my}) scale({S})">{mother}{pot}{hands}{steam}</g>
  {village}
</g>
{header}
{footer}
</svg>'''


html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>2027 teaser</title>
<style>* {{ margin: 0; }} body {{ background: {PAPER}; }} .v {{ display: none; width: 1080px; }} .v svg {{ display: block; }}</style></head>
<body>
<div class="v" id="post">{build(1350)}</div>
<div class="v" id="story">{build(1920)}</div>
<script>
  const pick = location.hash === "#story" ? "story" : "post";
  for (const d of document.querySelectorAll(".v")) if (d.id !== pick) d.remove();
  const el = document.getElementById(pick); el.style.display = "block"; el.id = "poster";
</script>
</body></html>
'''
pathlib.Path(__file__).with_name("poster.html").write_text(html, encoding="utf-8")
print("written")
