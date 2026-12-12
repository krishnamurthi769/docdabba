# DocDabba vs a food-delivery app: platform, data and family experience (December 2026)

Follows `docs/TECH-REVIEW-2026-12.md`. That one covered roles and missing features; this one covers how DocDabba differs
from Swiggy/Zomato, where the data goes, whether it is ready for production, and where a family gets stuck.

## 1. What is different from Swiggy or Zomato

| | Swiggy / Zomato | DocDabba |
|---|---|---|
| Who orders | The person who eats, hungry now | A worried family member, for someone who is ill |
| What decides the food | The customer's taste | The doctor's advice, checked by a Registered Dietitian |
| When | Any time, in 30 minutes | Fixed rides (8 AM, 7 PM), next day; locked at 8 PM |
| Order unit | One meal | A 7-day plan (plus a taste box and single items) |
| Supply | Restaurants with a menu | Home cooks cooking one shared, approved menu |
| Trust signal | Ratings, photos | Dietitian approval, the cooking video, the same cook every day |
| Biggest risk | Late or cold food | Wrong food for the illness (allergy, medicine clash, Red List) |
| Data held | Address, payment | Health data: illness, medicines, allergies. Must be kept little and deleted |

So the product cannot copy a food app's "browse, add to cart, pay". The core screen is "tell us the doctor's advice",
and every step has a human check before cooking. The code already follows this. The weak point is the family who has no
prescription photo, or whose photo the reader cannot read.

## 2. How the data moves

1. **Booking:** prescription photos go to the AI reader (OpenAI) once and are **not stored**. Only the reading (illness,
   medicines, notes) is saved with the family's name, phone and address, after they tick consent.
2. **Not confirmed in 24 hours:** deleted.
3. **Dietitian check:** Red List, allergy and medicine rules make a draft plan; the dietitian approves it.
4. **Payment:** UPI with the family's UTR, checked by staff.
5. **Every evening at 8 PM:** the next day's count is locked; the kitchen sheet and delivery sheet come from it.
6. **Messages:** each step queues one WhatsApp message (status only, never illness or food).
7. **After the plan:** erased automatically 90 days after it ends (`RETENTION_DAYS`), checked once a day. Families can ask
   for a copy or for deletion.

**Gaps found**
- `backend/` held **8 old database copies** (`docdabba.backup-before-*.db`) that erasure never reached. **Moved to the Recycle Bin on 2026-12-11**; empty the bin to remove them for good.
- SQLite file on one machine, no automatic backup, no encryption at rest.
- No table migrations: adding a column to an existing table breaks the live database. New features this month used new
  tables to avoid this.

## 3. Ready for production?

Ready for a **pilot of 20 families in one town, on one server, run by the founder**. Not ready for more, until:

| Need | Why | Effort |
|---|---|---|
| PostgreSQL + Alembic + daily encrypted backup | Health data; safe changes | 1–2 days |
| Delete the old `.db` copies | Erasure must be real | 5 minutes, founder's call |
| One deploy setup (Docker or a small VPS script) with HTTPS | Today it runs only on this laptop | 1 day |
| Rate limits and the message sender out of memory (Redis, job queue) | Needed only with more than one server | 1 day |
| Error alerts (Sentry) and an uptime check | Know before a family calls | half a day |
| CI that runs the 905 tests on every change | Catch breaks early | half a day |

## 4. Where a family gets stuck

Walked through the site as a family member at 10 PM with a sick parent.

| # | Pain | Effect | Status |
|---|---|---|---|
| U1 | Home page says **"Help Your Patients Recover Faster"** | Medical claim; breaks our rule and FSSAI advertising rules | **Fixed** |
| U2 | Home page, meta text and kitchen story say **"zero-oil, zero-spice"**, but several dishes have ½ tsp ghee, jeera or dry ginger | A false promise; a family that checks will stop trusting us | **Fixed:** "No frying, mild spice, measured ghee" |
| U3 | The only big button is "Upload Prescription & Book". No photo, or just wanting ganji tonight → dead end | Lost orders; this is the "ganji and hot water" need the company is built on | **Fixed:** second path on the home page and menu bar to `/items` |
| U4 | If the reader fails (blurry photo, AI down), the family sees an error and nothing else | Dead end at the worst moment | **Fixed:** the error now offers "Send the photo on WhatsApp"; staff type it in with the existing form |
| U5 | Ordered tonight → first box only the day after tomorrow (after 8 PM) | Feels slow next to 30-minute apps | Explained on screen already. Consider single items for the gap |
| U6 | Only 8 AM and 7 PM | A fever patient needs something warm at midday | Afternoon slot, needs menus (Tech review G1) |
| U7 | Pay by typing a UPI UTR | Older family members get this wrong | Fine for 20 families; payment gateway later |
| U8 | No rating after each day | A bad box goes unnoticed | Add a one-tap rating with the cooking video (next) |
