# 03. Solution

## What DocDabba does, step by step

1. **Discharge trigger.** A partner clinic gives the family a Recovery Diet Card with a QR code linking to the website
   and WhatsApp desk. [Playbook]
2. **Quick screening and upfront payment.** The family answers a few questions (recovery stage and fever; diabetes,
   dairy and other allergies) or sends a photo of the prescription, and pays 100% upfront by UPI. [Playbook, Built]
3. **A plan the dietitian checks.** The condition is matched to a recovery protocol. A 7-day menu is drafted. A
   Registered Dietitian approves it before anything is cooked. [Built]
4. **Batch cooking.** At 8:00 PM the next day's count is locked. Food is cooked fresh in one batch from standard
   recipes with exact weights, using boiled RO water and zero oil. [Playbook, Built]
5. **Fixed delivery.** Sealed steel dabbas at 8:00 AM and 7:00 PM, timed with medicines. One rider covers many homes in
   one area per trip ("one ride, many doors"). The rider collects yesterday's empty dabba. [Playbook]
6. **Proof and trust.** The cook films the day's cooking; the family gets the video. [Founder vision]

## The recovery protocol, using typhoid as the example [Playbook, Built]

Four rules: low fibre, high fluid, easily digested protein and carbohydrate, zero irritants. Seasoning only roasted
jeera, fresh ginger, a pinch of turmeric, rock salt, fresh coriander and ½ tsp pure ghee.

| Stage | Days | Morning box (8 AM) | Evening box (7 PM) | Purpose |
|---|---|---|---|---|
| 1. Soothing the gut | 1–2 | Thin moong dal khichdi; stewed peeled apple | Strained carrot and bottle-gourd soup; thin ganji or watery curd rice | No chewing strain; hydrates |
| 2. Rebuilding energy | 3–5 | Soft suji upma or 2 idlis with thin dal; 1 ripe banana | Moong dal soup; mashed rice and potato with ½ tsp ghee | Gentle calories and protein |
| 3. Strength building | 6–7 | Soft daliya or khichdi; thin buttermilk with jeera | Soft rice, thick moong dal, pumpkin/carrot mash; turmeric milk | Back to normal food safely |

**Red List, never packed for typhoid:** high-fibre millets and rotis (jowar, bajra, brown rice, raw oats); raw salads,
cucumber, onion, tomato, unpeeled fruit; chillies, garam masala, refined oils, heavy tadka; gas-forming foods
(cabbage, cauliflower, toor dal, rajma, chana). Only yellow moong dal.

## What is built in software [Built]

| Part | What it does |
|---|---|
| Website (Next.js) | Home page, plans, menus by condition, recipes, taste box booking, order tracking, privacy page |
| Prescription reader | Up to 6 photos or PDF pages; read twice by an AI model; photos and transcript deleted; only extracted facts kept |
| Condition and medicine rules | Understands English, Hindi, Kannada and shorthand; medicine names close to risky ones are treated as risky until a person checks |
| Rule engine | Picks the protocol, applies diabetes, low-salt, allergy and medicine-food rules, drafts 7 days, or sends to manual review. The AI never chooses food. |
| 20 protocols | Typhoid, dengue, viral fever, malaria, chikungunya, chest infection, UTI, loose motions, gastritis, jaundice, piles, after surgery, fracture, after delivery, diabetes, blood pressure, anaemia, TB, thyroid, senior care |
| Dietitian dashboard | PIN login; approve plans; sign off protocols; Red List foods refused unless overridden with a note |
| Payments | UPI link and QR; family enters the bank reference (UTR); staff confirm; nothing cooked before payment; the app never moves money |
| Family self-service | Skip a day, cancel, swap up to 2 dishes a day for safe ones, add paid extras, change the address for a day; all until 8 PM the evening before |
| Kitchen prep sheet | Totals every dish for the next day, plus labels per patient with allergies and alerts |
| Delivery sheet | Names, phones, addresses; marks each 8 AM and 7 PM box delivered or missed |
| WhatsApp messages | One message per step (booked, approved, paid, skipped, refunded, completed), never naming an illness or medicine |
| Manual order from WhatsApp | Staff type in the prescription; no AI and no cost |
| Taste box | One fixed mild box families or doctors can try before booking |
| Privacy | Orders erased 90 days after they end, or on request |

## What we build and run **first** [Recommendation]

The software is ahead of the business. For the first 60 days, run the simplest version:

- One condition (typhoid), one town, one kitchen, one or two partner clinics.
- WhatsApp number, UPI QR, the manual order form, the kitchen prep sheet and the delivery sheet.
- Leave the AI reader switched off until it is tested on real prescriptions with consent.
- Do not add features until 20 families have paid.

## Planned, not built [Founder vision]

- A network of home cooks (women) in each 3–4 km zone, cooking to the DocDabba Recipe Manual.
- Daily cooking videos sent to families and reused for marketing.
- An AI "dietitian assistant" that reads reports and suggests plans (partly built as the reader + rule engine;
  the final decision always stays with a Registered Dietitian).
- A third delivery (afternoon). The playbook and code use two.
- Referral tracking per clinic and a clinic dashboard (not built; see file 12).
