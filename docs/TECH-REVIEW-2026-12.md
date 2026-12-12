# DocDabba tech review (December 2026)

Reviewed the way a food-delivery platform team would review a new vertical: order flow, roles, kitchen, delivery,
payments, messaging, scale. Checked against what the founder wants DocDabba to be (`docs/startup-context/00-founder-positioning.md`).

**Overall:** the MVP is careful and well tested (886 backend tests pass, frontend type-checks). Safety rules (Red List,
allergies, medicines, dietitian approval), privacy (no images kept, erasure, retention) and the 8 PM lock are better
than most early food apps. The gaps are mostly in the *platform* side: who is allowed to do what, the parts of the
founder's model that were never built, and things that will break past one kitchen.

## 1. Mistakes to fix now

| # | Problem | Why it matters | Fix |
|---|---|---|---|
| M1 | **One shared PIN for every staff member, and the name is typed by hand.** Anyone with the PIN (a rider, a cook) can approve a diet plan and sign it with any name. | "Only a Registered Dietitian approves menus" is our most important rule, and the app can't prove who approved. | Personal staff accounts with roles: dietitian, ops, kitchen, rider. Only a dietitian account can approve plans, sign off protocols and approve family recipes; the approval records the dietitian's registration number. **Built in this round.** |
| M2 | Messages and pages promise "8 AM and 7 PM" and "7-day plan" in many places. | The founder's model is morning/afternoon/evening and 7- or 15-day plans. Copy and code will drift apart. | Keep for the pilot, but treat as one decision (see G1, G2) and change everywhere at once. |
| M3 | Rate limits and the WhatsApp sender live inside one server process. | Two servers (or a restart) lose the limits and could double-send. | Fine for the pilot. Before scaling: Redis for limits, a proper job queue for messages. |

## 2. Founder requirements that are missing

| # | Requirement | Status before this round | Plan |
|---|---|---|---|
| G1 | Morning, **afternoon**, evening slots | Only 2 boxes (8 AM, 7 PM) in menus, kitchen, delivery and messages | Open decision with Kavya (ops cost of a third shift). Needs dietitian afternoon menus first. Not built. |
| G2 | **15-day** plans | Only 7 days (`PLAN_DAYS = 7`) | Needs dietitian-approved menus for days 8–15. Then make plan length per order. Not built. |
| G3 | **Single items**: ganji, ragi kanji, hot-water flask, without a plan | Not possible; only a fixed taste box | **Built in this round**: an item order (no prescription, staff call to confirm, pay at the door), on the kitchen and delivery sheets. |
| G4 | **Cooking video for every order**, sent on WhatsApp after delivery | Not built | **Built in this round**: kitchen adds a video link per day and slot; each family gets it on WhatsApp once their box is marked delivered. |
| G5 | **Many home ammas** (marketplace) | One kitchen; no cook records, capacity or payouts | Next: cook profiles, FSSAI number per cook, daily capacity, assigning orders, payout ledger. Waits for the commission decision. |
| G6 | **One ride, many doors**: riders and routes | Delivery sheet lists stops but has no rider, order of stops or proof of delivery | Next: rider accounts (role exists now), stop order by area, photo or OTP proof, rider pay per drop. |
| G7 | Serviceable area | Any address is accepted | Next: list of served PIN codes/areas; reject or waitlist others. |

## 3. Food-delivery basics to add before real scale

- **Payments:** UPI with a UTR typed by the family and checked by hand. Fine for 20 families. Later: a payment gateway
  (Razorpay/Cashfree) with webhooks, auto-refunds, and invoices with GST once turnover needs it.
- **Database:** SQLite now; move to PostgreSQL (already supported by setting `DATABASE_URL`) before going live on a server,
  with daily backups. Add Alembic migrations instead of `create_all`.
- **Monitoring:** error tracking (Sentry), uptime checks, and a daily summary (orders, missed boxes, unpaid).
- **Ratings:** a simple 1–5 rating per day and a complaint flow, so a bad cook or rider shows up early.
- **Rider app:** a mobile page with today's stops in order, call button, maps link and "delivered" button (no full app needed).
- **Cook app:** a mobile page with tomorrow's prep list, the hygiene checklist, and video upload.

## 4. What was built in this round

1. Staff accounts with roles (M1).
2. Single-item orders (G3).
3. Cooking video per order (G4).

See `README.md` for how to set them up.
