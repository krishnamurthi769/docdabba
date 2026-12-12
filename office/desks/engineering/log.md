# Work log: Dev, Engineer

Newest entries at the top. Format:

```
## YYYY-MM-DD: <task>
- Done:
- Files:
- Open items:
- Needs from:
```

## 2026-12-10: Joined DocDabba
- Done: Read the handbook and the startup context.
- Open items: none yet.

## 2026-12-11: Tech review and first fixes (founder asked for a food-delivery-platform review)
- Done: Reviewed backend and frontend against the founder's model. Wrote `docs/TECH-REVIEW-2026-12.md`.
  Built: (1) personal staff accounts with roles (dietitian / ops / kitchen / rider); only a dietitian account approves
  plans, protocols and family recipes, and the record shows the registration number; (2) single-item orders
  (`/items`: ganji, kanji, ragi malt, moong soup, hot-water flask) on the taste-box flow; (3) cooking video per day and
  slot, sent on WhatsApp to every delivered box.
- Files: backend main.py, settings.py, schemas.py, database.py (new tables taste_items, cooking_videos), taste.py,
  kitchen.py, notify.py, privacy.py, .env.example, WHATSAPP_TEMPLATES.md; tests test_staff_roles.py,
  test_cooking_video.py, test_items.py; frontend Dashboard.tsx, KitchenSheet.tsx, CookingVideos.tsx (new),
  ItemOrder.tsx (new), app/items/page.tsx (new), TasteDesk.tsx, Track.tsx, Footer.tsx; README.md.
- Open items: afternoon slot and 15-day plans (need dietitian menus first); home-cook registry and payouts (needs the
  commission decision); rider route order and proof of delivery; served-area check; Alembic migrations before Postgres.
- Needs from: founder: item prices and the list of staff accounts. Kavya: is a third (afternoon) ride worth it?
  Swathi + dietitian: afternoon menus and days 8-15.

## 2026-12-11: Platform, data and family-experience review
- Done: Wrote `docs/PLATFORM-AND-UX-REVIEW-2026-12.md` (DocDabba vs Swiggy/Zomato, data flow, production readiness,
  family pain points). Fixed on the website: removed "Recover Faster" (medical claim), "zero-oil, zero-spice" (untrue:
  some dishes have ghee, jeera, dry ginger) and "FSSAI Registered" (shown only once the number is set); added a
  no-prescription path to `/items` on the home page and menu bar; scanner errors now offer WhatsApp.
- Files: frontend app/page.tsx, app/layout.tsx, components/KitchenStory.tsx, Navbar.tsx, Scanner.tsx.
- Open items: 8 old `.db` copies in backend/ hold test or real data outside erasure (founder to decide); deploy setup,
  Postgres + Alembic + backups, CI, error alerts; daily one-tap rating.
- Needs from: Founder: decision on the old database copies. Meera: posters and captions must also drop "zero-oil" and "faster".

## 2026-12-11: Website redesign (founder asked for a creative, app-like look; references: food apps, ether.dev)
- Done: New home page (glow hero with example order cards, search-style booking bar with illness chips, round "What does
  the patient need?" row, 4-step how-it-works, plan cards, "Delivery apps bring everything. Except this." band, cooking
  video section, hospitals). Floating glass top bar; bottom tab bar on phones (Home, Menu, Scan, Ganji, Track).
  Rounded cards, pills and fields across menu, ganji, taste box, track and recipes pages. Ganji page has photos.
- Images: 7 Pexels photos reused from the teaser (licence-free), no people's faces; added to lib/credits.ts.
- Kept honest: example screens are labelled "Example"; no ratings, counts or testimonials.
- Files: frontend app/page.tsx, app/globals.css, components/Navbar.tsx, ItemOrder.tsx, MenuBrowser.tsx, TasteBox.tsx,
  Track.tsx, Recipes.tsx, lib/credits.ts, public/images/*.jpg (7 new).
- Open items: KitchenStory, RecoveryNetwork and Protocol components are no longer on the home page (still in the code;
  OrderDesk uses Protocol helpers). Admin dashboard kept its own look.

## 2026-12-11: Home page motion (founder: less text, fewer tabs, more motion, GSAP)
- Done: Added gsap 3.15.1 + @gsap/react (GSAP standard no-charge licence). Top menu cut to 3 tabs (Menu, Ganji, Track).
  Home page now: hero with word-by-word reveal and floating example cards; "Who is it for?" round pictures; a pinned
  scroll story (5 steps, a few words each, photos change as you scroll); "Apps bring biryani at midnight" struck
  through as you scroll, then "We bring ganji at 8 AM."; short plan cards; short hospitals block.
  All motion is off for people whose device asks for reduced motion (a still version of the story is shown instead).
- Files: frontend components/home/{motion.ts,Reveal.tsx,Hero.tsx,Story.tsx,Contrast.tsx}, app/page.tsx, Navbar.tsx,
  package.json.

## 2026-12-11: Inner pages redesigned (founder: Menu/Ganji/Track looked messy; "why the tab name Ganji?")
- "Ganji" tab renamed "Quick order" (bottom bar: "Order"). Page is now a small shop: photo cards with Add / - n +,
  a floating basket bar, and the name/address/day/time form appears only after something is picked.
- Menu: round picture buttons (Fever, Stomach, Surgery, Mother, Long-term), illness chips, day circles 1-7,
  allergy pills, 8 AM / 7 PM cards with a photo each, one "Book this plan" bar. Far less text.
- Track: "Where is my dabba?" with the form on glass beside a photo and an "Example" status card.
- New shared PageHead (glow header under the floating nav).
- Fix: the founder's website server was started with NEXT_PUBLIC_API_URL=http://localhost:8001 (overrides .env.local),
  so pages called port 8001 while the API ran on 8000 -> "could not load the list". API now runs on 8001 (terminal c1).
  lib/site.ts also rewrites localhost -> 127.0.0.1. Open: decide one port (8000 or 8001) and set it in one place.

## 2026-12-12: Order form fixes + recipes page redesign
- Quick order: day buttons no longer spill out of the card (fieldset min-w-0, wrap on wider screens); basket bar
  hides while the form is on screen; top bar glass made near-opaque so page text doesn't show through.
- Recipes: PageHead "Cook it at home.", chips (All/Fever/Stomach/Surgery/New mother/Long-term) instead of a dropdown,
  round search, photo cards with minutes; recipe popup is a rounded sheet with a photo, numbered steps.
- Open: recipe photos are picked by illness, not by dish (e.g. "Warm jeera water" shows a soup photo). Needs real
  photos of our own dishes, ideally stills from the cooking videos.

## 2026-12-12: "Ammas" on the home page (founder: "add mothers elements, we have mothers also here")
- New section components/home/Ammas.tsx after the biryani/ganji moment: "Not chefs. Ammas."; three points (she knows
  this food / the dietitian sets the plan / you see her cook); "Our first amma: the founder's own mother" (from
  00-founder-positioning.md; founder to confirm it may be public); a hand-drawn amma stirring a steel pot (steam and
  ladle move with GSAP); floating dish tags; a scrolling "Amma's ganji ✦ Amma's rasam…" strip.
  Drawn, not a stock photo, so no stock person is ever shown as our cook.
- "Cooking at home" -> "Amma is cooking" in the hero and Track example cards; story step 3 -> "An amma cooks it."
- "You cook like this? Talk to us" WhatsApp link shows only once NEXT_PUBLIC_WHATSAPP_NUMBER is set.
- Open: no cook sign-up form yet (Kavya's onboarding flow).

## 2026-12-12: Home page made real-world (founder: "looks very generic, AI and bot kind")
- Checked against office/design-studio/anti-generic-checklist.md: the old page hit the kill list (glowing orbs, grid
  of tick icons, glass cards). Rebuilt on the brand book's own language (prescription poster):
  - Hero: terracotta + grain, "The doctor wrote 2 words. The family has 47 questions." A prescription is written live
    in biro while a pen travels along each line; red pen circles "Light diet."; arrow; the family's sticky note slaps on
    and fills with questions ("+41 more" counts up); gold stamp "We cook the answer." thuds and the table shakes.
    Pointer parallax on desktop. Medicines are drawn as illegible scrawl (no real drug doses on the site); paper says
    "Example prescription. Not a real patient."
  - Story: a fridge door on kitchen tiles. Each of the 5 steps sticks on with a magnet or tape as you scroll
    (prescription, dietitian's diet card, polaroid of amma's pot, 8 AM dabba / 8 AM tablet timetable, "video came" note);
    a takeaway biryani menu (fictional name) gets crossed out in red pen.
  - Contrast: red-pen scribble through "Apps bring biryani at midnight"; "ganji at 8 AM" in handwriting.
  - Ammas: her recipe notebook (ruled, margin, holes), biro recipe written in, dietitian's red tick, and a biro doodle
    of amma at the stove that draws itself on scroll. Floating pills and icon boxes removed.
- Fonts: Kalam (OFL, Indian handwriting) via next/font, same mechanism as Plus Jakarta Sans.
- .glow is now flat cream (no orbs); .grain is SVG feTurbulence per the brand book.

## 2026-12-12: Full check of the site (founder: "all API calls, each tab, pages, update, check alignment")
- Restyled the rest of home: "Who's unwell at home?" as tilted photo prints with handwritten labels; plan cards
  taped on with a red "Dietitian checks first" stamp and typewriter prices; hospitals block on deep green with the
  form as a paper "request slip". Accent words site-wide are now handwriting (Kalam), not italic serif.
- API: backend pytest 905 passed. Live against the API: 32 calls OK (public GETs, staff GETs after login, bad input
  gives clean 4xx, no-login gives 401, wrong PIN gives 401). Every frontend API path maps to a real route.
- Clicked through: all 13 home links (200); menu: 5 groups / 20 illnesses / 7 days each have dishes, allergy toggles
  cross out dishes; upload window opens with the plan preselected; quick order end-to-end (test order IT-GGYNKR,
  tracked, then cancelled; WhatsApp is off so nothing was sent); recipes: 6 filters, search, 3 popups; taste box list;
  staff dashboard: all 10 tabs load without errors.
- Alignment: no sideways scroll or element past the screen edge on any page at 390, 768 and 1280 px.
- Ops: the API now runs on 8001 (terminal "DocDabba API 8001") and frontend/.env.local points at 8001.
  Added .claude/launch.json ("website") to start the site.
- Not yet restyled: the order view after tracking, the upload window, the staff dashboard (functional, plain).

## 2026-12-12: Project on GitHub
- Public repo (founder's choice, for the team): https://github.com/krishnamurthi769/docdabba
- Added README (front page), docs/HOW-IT-WORKS.md (old README), SECURITY.md, CONTRIBUTING.md, .gitattributes,
  root .gitignore (no .env, databases, backups or rendered .mp4) and CI (API tests + website typecheck/build).
- CI failed at first: a fresh install pulled newer httpx2/httpcore2. Fixed with backend/constraints.txt (exact
  versions that pass). CI is green.
- Uploads drop on this connection: push big changes in small commits.
