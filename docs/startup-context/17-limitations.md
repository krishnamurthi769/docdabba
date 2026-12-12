# 17. Limitations

What DocDabba does not do: some limits are by design, others are just "not yet".

## By design (we will keep these)

- **Not medical treatment.** DocDabba is hygienic clinical food delivery. It supports recovery alongside the doctor's
  treatment. It does not diagnose, prescribe, or replace a doctor. No hospital or pharmacy licence is needed. [Playbook]
- **No cure claims.** Never "cures", "heals" or "faster recovery".
- **AI never chooses food.** The AI copies words from documents; fixed rules and a Registered Dietitian decide.
  [Built]
- **Some patients are always planned by hand:** kidney disease, cancer, pregnancy, children under 12, and anything
  the system cannot place. [Built]
- **Scans and lab reports describe, they do not diagnose.** Without a written diagnosis, the plan is only a suggestion
  to the dietitian. [Built]
- **Nothing cooked before payment** is confirmed by staff. The app never moves money. [Built]
- **A locked day never changes.** Changes close at 8 PM the evening before. [Built]
- **Messages never name an illness, medicine or food**, only status and a link. [Built]
- **Not an on-demand food app.** No ordering at 2 PM for 2:30 PM.

## For now (may change)

| Limitation | Why | Possible change |
|---|---|---|
| Only 7-day plans in software | Simplicity | 14- and 30-day plans |
| Two deliveries a day | Cost, and matched to medicine times | Optional third (afternoon) drop as a premium |
| Only typhoid is fully signed off | No dietitian review yet for the other 19 | Dietitian sign-off |
| One town, 3–4 km radius | Delivery time and cost | More zone kitchens |
| Home kitchen capacity: about 15 patients a day | One cook | Partner home cooks |
| No referral tracking per clinic | Not built | Clinic QR + referral report |
| No automated route planning | Not built | Group and order stops by zone |
| No completion or margin dashboard | Not built | Weekly metrics page |
| AI reader not tested on real prescriptions | Needs consent and real data | Pilot test |
| One API process (in-memory limits) | Simple setup | Redis |
| SQLite database | Pilot scale | PostgreSQL + Alembic |
| Extras and taste box have no price set | Business decision pending | Set in settings |
| English website | Speed | Kannada, Hindi |
| No in-app online payment gateway | UPI with UTR check is free and simple | Payment gateway later |

## Known content gaps to fix

- Some recipes differ slightly from the playbook: two soups add pepper (not on the playbook's seasoning list), the clear
  vegetable soup leaves out ginger, and khichdi has no ½ tsp ghee and uses spoons, not grams. Recipes are for one
  portion; the playbook's 5-patient batch quantities are not in the code.
- The home page shows "FSSAI Registered" before registration exists. Show it only after registering.
