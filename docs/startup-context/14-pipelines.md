# 14. Pipelines

How things move through DocDabba, step by step.

## 1. Customer journey

```
Discharge at a partner clinic
  → family gets the Recovery Diet Card (QR)
  → scans QR: website or WhatsApp
  → sends prescription photo, or answers screening questions
  → plan drafted from the protocol
  → Registered Dietitian approves
  → family pays by UPI and enters the bank reference (UTR)
  → staff confirm payment
  → food from the next unlocked day
  → 8 AM and 7 PM boxes for 7 days (skip, swap, extras allowed until 8 PM the day before)
  → day-7 feedback, testimonial, offer of a longer plan
  → data erased 90 days after the plan ends
```

## 2. Order pipeline in the software [Built]

| Step | What happens | Code |
|---|---|---|
| 1. Scan | Family consents and uploads up to 6 pages. Photos are checked, EXIF removed, read twice by the AI with `store=False`, then deleted. Order status `SCANNED`. | `main.py`, `vision.py` |
| 2. Interpret | The two readings are compared. A medicine seen once, or a different diagnosis, goes to a person. `conditions.py` and `drugs.py` decide what words mean. | `interpret.py` |
| 3. Rule engine | Finds the protocol; applies comorbidity, medicine, allergy and Red List rules; drafts 7 days or sets `MANUAL_REVIEW_REQUIRED`. The AI has no field for food. | `rule_engine.py` |
| 4. Confirm | Family confirms; the order goes to the dietitian. Unconfirmed scans are deleted after 24 hours. | `main.py` |
| 5. Approve | Signed-in dietitian approves (`APPROVED`); Red List foods refused unless overridden with a note. | `main.py` |
| 6. Pay | Bill `DUE` → family enters UTR (`CLAIMED`) → staff check the bank (`PAID`). Nothing is cooked before `PAID`. | `fulfilment.py` |
| 7. Cook | The kitchen prep sheet totals dishes for paid orders for a date. | `kitchen.py` |
| 8. Deliver | The Deliveries tab marks each 8 AM and 7 PM box. | `main.py` |
| 9. Change or cancel | Skip, swap, extras, address change, cancel; refunds for days not yet locked. | `fulfilment.py`, `choices.py`, `extras.py` |
| 10. Erase | 90 days after the plan ends, or on request. One ledger line stays (reference, money, dates). | `privacy.py` |

Alternative entry: **manual order from WhatsApp**. Staff type in what the prescription says; no AI, no cost; the same
rules, approval and payment apply.

## 3. Daily kitchen and delivery clock [Playbook]

| Time | Step |
|---|---|
| 8:00 PM | Lock the next day's count; soak grains |
| 6:00 AM | Start batch cooking |
| 7:15 AM | Taste and salt check; pack and label |
| 7:30–8:30 AM | Morning route |
| (afternoon) | Wash and sanitise returned dabbas; buy fresh produce; prepare evening batch |
| 6:30–7:30 PM | Evening route; collect empty dabbas |

Hygiene at every step: boiled and cooled RO water; vegetables soaked 5 minutes in lukewarm salt water before peeling;
hairnet and clean hands; dabbas washed in hot water; sealed label with patient name, stage, time and FSSAI number;
no reheating.

## 4. Delivery route ("one ride, many doors")

```
Locked list of addresses for the slot
  → group by zone (3–4 km)
  → order stops along the road
  → one rider, 10–15 drops, one trip
  → swap full dabba for yesterday's empty one
  → mark each drop delivered or missed
```
Route ordering is not automated yet; the delivery sheet is a list.

## 5. Home-cook onboarding [Founder vision, Playbook]

```
Find candidate (word of mouth, self-help groups)
  → kitchen visit and hygiene check
  → FSSAI basic registration (help her apply)
  → training on the Recipe Manual (exact weights, 5-patient batches)
  → blind trial cook, tasted and weighed by the founder
  → 1-week shadow period with low volume
  → live: fixed payout per patient; daily video; surprise audits
  → removed after a hygiene failure or repeated complaints
```

## 6. Clinic referral

```
Visit with tasting box and cards
  → written tie-up with the clinic administration
  → clinic-specific QR on the cards
  → family scans and books (no patient data passed by staff)
  → order records the clinic
  → monthly statement and referral share paid to the clinic
  → review visit every 2 weeks
```
The "order records the clinic" step is not built yet.

## 7. Content and trust

Founder's rule (2026-12-11): **every confirmed order gets a cooking video, sent to the family on WhatsApp after
delivery.** Rules for consent, privacy and hygiene are in `00-founder-positioning.md`, "Trust: the cooking video".

```
Plan confirmed and paid
  → cook records the batch being prepared (hands, pots, clean kitchen)
  → rider delivers the dabba
  → after delivery, the clip goes to that family on WhatsApp
  → best clips edited into posts and ads (with consent)
  → testimonials collected at day 7 (with consent)
```

## 8. New protocol

```
Draft from general dietary practice (dishes tagged in dishes.py)
  → automated tests: no Red List clash, no undeclared allergen, no cure claim
  → Registered Dietitian reviews and signs off in the dashboard
  → any later edit cancels the sign-off
  → export_protocols.py updates the website
```
