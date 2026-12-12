# DocDabba Design Studio: brand book

Every poster from the studio follows this. It is a system, not a template: the idea changes every time, the bones stay.

## Who we are talking to

The **tired caregiver**: a daughter, son, mother or spouse looking after someone just home from hospital. Worried,
short on time, buried in advice. Secondary: students and working people sick and alone in a PG or rented room.
They scroll fast. We have 3 seconds.

## What we promise (only this)

Dietitian-checked recovery menus from the prescription · home-cooked, zero oil, zero spice where the condition needs
it · a different menu each day within the doctor's advice · sealed steel dabbas at 8 AM and 7 PM · prepaid weekly
plans from ₹1,500.
**Never:** cure, heal, faster recovery, "doctor recommended" (unless a named doctor agreed in writing), fake reviews,
fake numbers, real patients or real clinics without written consent.

## Brand tokens

| Token | Hex | Use |
|---|---|---|
| Terracotta | `#b84a27` | Main background, emphasis words |
| Cream | `#fbf3df` | Text on dark, paper |
| Ink | `#1f1a17` | Text, outlines, stamp shadows |
| Gold | `#f2ae1c` | The twist: stamps, highlight words, stickers |
| Deep green | `#0e4b45` | Brand band, logo, trust |
| Sage | `#3d6b59` | Calm backgrounds |
| Biro blue | `#1d3a8a` | Doctor's handwriting |
| Red pen | `#d3312a` | Circles, arrows, corrections (sparingly) |

One flat background colour per poster, with grain (SVG `feTurbulence`, multiply, ~25–35%).

## Type

- Headlines: **Plus Jakarta Sans 800**, tight tracking (−0.03 to −0.04em), line-height ~1.0. File:
  `launch-kit/campaign/jakarta-latin.woff2`.
- Handwriting (installed on Windows): `Ink Free` (family notes), `Segoe Script` (doctor's scrawl), `Segoe Print`.
  Jitter letters (random small rotate/offset per letter, seeded) so no two letters match.
- Receipts and labels: `Consolas` / `Courier New`.
- Kannada or Hindi words are welcome when they make it real (check spelling with a native speaker before posting).

## Logo

`frontend/public/brand/docdabba-logo-horizontal.svg` (and `-reversed.svg` on dark). Small, in the footer or a band.
The idea is the hero, not the logo.

## Layout system (the Zomato / Blinkit school)

1. **One human truth** per poster. The joke is the insight; the product is the punchline.
2. **Headline first,** big and tight, top-left, readable at thumbnail size.
3. **One hero visual**: a real object, a real-looking scene, or a bold illustration. Never a collage of icons.
4. **One twist** in a gold stamp, sticker or band: the DocDabba answer.
5. **Small sign-off**: logo + one action ("WhatsApp the prescription · docdabba.in").
6. Asymmetric, with breathing room. Nothing else.

## Sizes (render all from one HTML file)

| Size | For |
|---|---|
| 1080 × 1350 | Instagram and Facebook feed, LinkedIn |
| 1080 × 1920 | Stories, Reels cover, WhatsApp status |
| 1080 × 1080 | WhatsApp share, Google Business Profile, X |
| 1600 × 900 | X, LinkedIn, Facebook link posts, YouTube community |

Keep text and faces out of the top 250 px and bottom 300 px of the story size (app UI covers them).

## How posters are built

HTML + CSS + inline SVG, rendered to PNG with Playwright (system Python, `channel="chrome"`). Copy the pattern in
`launch-kit/prescription-poster/` (`poster.html` with `?f=post|story|square|wide`, and `shoot.py`). Each new poster
gets its own folder in `launch-kit/<short-name>/` with the HTML, the shoot script and the PNGs.

Existing photo assets: `launch-kit/campaign/art/` (amma.jpg, grandpa.jpg, dabba_sealed.png, tiffin.png). The food
stickers in `launch-kit/rider/food/` carry CC licences; read `launch-kit/rider/credits.txt` before reuse.
