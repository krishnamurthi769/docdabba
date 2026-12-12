# 10. Subscription plans

## Plans and prices

| Plan (package) | Conditions covered | Price | Status |
|---|---|---|---|
| **Fever & Typhoid Care** | Typhoid, dengue, viral fever, malaria, chikungunya, chest infection, urine infection | ₹1,500 / 7 days | Typhoid ready; others need dietitian sign-off |
| **Post-Surgery Soft Diet** | After surgery, fracture and bone surgery | ₹1,800 / week | Drafted |
| **Maternity & Post-Partum** | After delivery | ₹2,200 / week | Drafted |
| **Stomach & Liver Care** | Loose motions and vomiting, acidity and ulcer, jaundice, piles | Price on request | Drafted |
| **Long-Term Care** | Diabetes, blood pressure and heart, anaemia, TB, thyroid, senior citizens | Price on request | Drafted |
| **Personal Plan** | Kidney, heart, liver and cancer care; pregnancy; children under 12; anything not listed | Price on request; planned by a dietitian by hand | Manual only |

Source: `PACKAGES` in `backend/protocols.py` and the playbook. Metro price in the scaled model: ₹3,500 a week
(₹500 a day).

## What one plan includes

- 7 days, 2 boxes a day: morning (8 AM) and evening (7 PM). [Playbook, Built]
- Menu by recovery stage, checked by a Registered Dietitian.
- Sealed steel dabba (or tamper-proof container) with a label: patient name, meal stage, time stamp, FSSAI number.
- WhatsApp updates at each step; no illness or medicine named in messages.
- The rider collects yesterday's empty dabba.

## Rules for families [Built]

| Action | Rule |
|---|---|
| Start date | Paid before 8 PM IST → food starts the next day; after 8 PM → the day after |
| Skip a day | Allowed until 8 PM the evening before; the plan moves forward a day |
| Swap a dish | Up to 2 swaps a day, only for dishes of the same kind that pass all the patient's rules; only if the dietitian left the menu open |
| Leave out a side item | Fruit, drink or small bite; never the main dish or the day's only protein |
| Add paid extras | Caregiver meal, coconut water, fruit bowl, extra soup; paid at the door; only if safe for this patient |
| Different address for a day | Allowed (for example a relative's home or the hospital) |
| Cancel | Until 8 PM the evening before; money back for days not yet locked; staff send the refund and record the reference |
| Locked day | A day locked at 8 PM never changes |

## Single items, no plan [Founder vision]

Anyone can order **one item when needed**, without a plan: a flask of hot water, rice ganji, ragi kanji and other
simple pathya items. Prices: not set. Not built yet (the MVP has a taste box and extras only alongside a plan).
Watch out: single orders don't fit "one ride, many doors" (they come at random times), so they may need fixed
delivery slots or a minimum order. Kavya and Farhan to check.

## Planned plan types [Founder vision, Playbook]

- **15-day plans** for slower recoveries (founder, 2026-12-11; the playbook said 14-day; the code supports 7 today).
- **30-day maternity and chronic-care subscriptions**, to keep customers after the acute week.
- **3 deliveries a day** (morning, afternoon, evening) as a premium option. [Founder vision; not in the playbook]
- **Taste box** before booking (built). Free **Doctor Tasting Box** for clinic outreach. [Playbook]

## Pricing logic

- ₹1,500 a week is about ₹107 a box: cheaper than a delivery-app meal, close to a tiffin, with a dietitian behind it.
- Hypothalamus charges about ₹4,200 a week in Mumbai. That leaves room to raise prices in metros (₹3,500 a week).
- Longer plans should cost less per day, to reward staying.
