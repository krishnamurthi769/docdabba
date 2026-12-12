# How DocDabba works (technical detail)

Back to the [README](../README.md).


## Run it (Windows PowerShell)

Python 3.12 and Node 22 are needed.

Backend, in one terminal:

```powershell
cd D:\dd\backend
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env      # then fill in OPENAI_API_KEY and ADMIN_PIN
.\.venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

Frontend, in a second terminal:

```powershell
cd D:\dd\frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

Site: http://localhost:3000. Dashboard: http://localhost:3000/admin. API docs: http://localhost:8000/docs.

## Test it

```powershell
cd D:\dd\backend
.\.venv\Scripts\python -m pytest -q
```

To try the whole flow without an OpenAI key, start the stand-in and point the SDK at it. It always returns the same typhoid patient, so never use it with real people.

```powershell
.\.venv\Scripts\python tests\mock_openai.py 8099
```

```powershell
$env:OPENAI_BASE_URL="http://127.0.0.1:8099/v1"; $env:OPENAI_API_KEY="test"; $env:DATABASE_URL="sqlite:///./trial.db"; .\.venv\Scripts\python -m uvicorn main:app --port 8000
```

## How an order moves

1. `POST /api/v1/scan-prescription` needs consent. Up to six pages (JPG, PNG, WEBP or PDF) are checked, cleaned of EXIF, read twice by OpenAI with `store=False`, and dropped. The transcript is dropped too; only the extracted fields are saved.
2. `interpret.py` turns the two readings into facts, then `rule_engine.py` finds the protocol for the condition and either drafts a 7-day plan or sets `MANUAL_REVIEW_REQUIRED`. The AI schema has no field for food.
3. `POST /api/v1/orders/{id}/confirm` sends it to the dietitian. Scans nobody confirms are deleted after 24 hours.
4. `PATCH /api/v1/orders/{id}/approve` needs a signed-in dietitian. Red List foods are refused unless overridden with a note.
5. The family opens `/track` with their booking reference and mobile number, pays by UPI and enters the UTR. Staff check the bank and confirm. Nothing is cooked before that, and the app never moves money.
6. `GET /api/v1/kitchen/prep-sheet?date=` totals every dish for paid orders. Payment confirmed before 8 PM IST starts the next day.
7. Families can skip days or cancel until 8 PM the evening before. A locked day never changes. Cancelling returns the money for days not locked; staff send it and record the reference.
8. On the order page a family can change up to two dishes a day. `choices.py` offers only dishes of the same kind, from the same stage or the dish's listed replacements, that pass the protocol, comorbidity, medicine, allergy, texture and Red List rules, and keep the day's protein. Manual-review orders start fixed; the dietitian can open or fix any menu. The approved plan itself is never edited.
9. The Deliveries tab shows names, phones and addresses only, and marks each 8 AM and 7 PM box.

## How a page is read

- `vision.py` flattens shadows, finds a distant page, and sends small overlapping close views, so a slow connection does not time out.
- Two independent readings are compared. A medicine seen only once, or a different diagnosis, goes to a dietitian, and every possible food rule still applies.
- The AI copies words. `conditions.py` (English, Hindi, Kannada and shorthand) and `drugs.py` decide what they mean. A name one or two letters from a risky medicine keeps that medicine's rule until a person checks.
- Scans and lab reports describe; they do not diagnose. Without a written diagnosis the family can name the illness, and the plan is only ever a suggestion to the dietitian.
- Models are set in `.env`. `gpt-6.2-sol` was chosen by measurement in November 2026. OpenAI has announced that its dated GPT-4o models stop on 14 January 2027.

## Families adjust their plan

On the order page a family picks a day and can: swap a dish for a safe one, leave out a side item (fruit, drink, small bite; never the main dish or the day's only protein), add paid extras (caregiver meal, tender coconut water, fruit bowl, extra soup), skip the day, or send that day's boxes to another address. Up to two dish changes a day; everything closes at 8 PM the evening before. Patient extras are offered only when the dish passes that patient's rules, and only if the dietitian left the menu open. Extras are paid at the door; the Deliveries page shows what to collect. Set their prices in `backend/.env`; an extra without a price is not offered.

## Recipes

`backend/recipes.py` has a one-portion recipe for every dish. Tests check that no recipe adds an allergen its dish does not declare, breaks the Red List of a menu it is on, or promises a cure. `/recipes` shows them by condition. Families can ask for a call or video session with the cook (Kitchen & delivery, Cooking help), and share a family recipe; it is published only after a dietitian approves it and picks the conditions, and its phone number is removed then. A Registered Dietitian should read the recipes before launch. After editing them, run `export_protocols.py`.

## Orders from WhatsApp and the taste box

- **Add order from WhatsApp** (Orders tab): staff type in what the prescription says. No photo is uploaded and no AI is used, so it costs nothing to run. The same food rules, approval and payment apply.
- **Taste box** (`/taste`): one fixed, mild box a family can try before booking. Staff call to confirm each one; only confirmed boxes reach the kitchen and delivery sheets. Set `TASTE_BOX_PRICE` in `backend/.env`, or leave it empty and tell the price on the call.

- **Ganji and hot water** (`/items`): single items without a plan or prescription: thin ganji, rice-moong kanji, ragi malt, moong soup, a 1-litre hot-water flask (up to 4 of each). Same flow as the taste box: staff call to confirm, pay at the door, they appear on the kitchen and delivery sheets, and the family can track or cancel with the `IT-` reference. Prices: `GANJI_PRICE`, `KANJI_PRICE`, `RAGI_MALT_PRICE`, `MOONG_SOUP_PRICE`, `HOT_WATER_FLASK_PRICE` in `backend/.env` (empty: tell the price on the call).

## Staff accounts and roles

The shared `ADMIN_PIN` is for the pilot only: anyone with it can approve a plan under any name. As soon as more than one person signs in, set `STAFF_ACCOUNTS` in `backend/.env` (format in `.env.example`). Then:

| Role | Can do |
|---|---|
| `dietitian` | Everything, and the only role that approves plans, signs off protocols and approves family recipes. The approval records the registration number. |
| `ops` | Orders, payments, refunds, messages, taste box and items, deliveries, kitchen sheet, privacy. Cannot approve food. |
| `kitchen` | Kitchen sheet, cooking videos, cooking-help requests. |
| `rider` | Deliveries sheet only. |

Removing someone from `STAFF_ACCOUNTS` and restarting signs them out at once.

## Cooking video

On the Kitchen sheet, paste one video link per slot (morning, evening) on the day it was cooked: film the pot and hands only. Every family whose box is marked delivered gets it on WhatsApp once (template `docdabba_cooking_video`), including taste boxes and single items. A box marked delivered after the link is added gets it then.

## WhatsApp messages

Every step (booking received, plan approved, payment, skipped day, missed box, cancellation, refund, plan complete, taste box) queues one WhatsApp message. Messages give status and a link, never an illness, medicine or food. Without Meta's WhatsApp Business Platform, staff send each one from the Messages tab with one click. With `WHATSAPP_TOKEN` and `WHATSAPP_PHONE_NUMBER_ID` set, they go out automatically as the templates in `backend/WHATSAPP_TEMPLATES.md`, which Meta must approve first. Utility messages cost about Rs 0.12 each plus GST (2026).

## Privacy

`privacy.py` erases an order 90 days after it ends, or at once when a family asks on the order page and no food or money is outstanding. One ledger line stays: reference, money, dates. The write-ahead log is emptied after every erasure. **Database backups are not touched:** delete old `docdabba.backup*.db` files yourself. Have a lawyer check `/privacy` before launch; DPDP Act duties apply from 13 May 2027.

## Conditions

Twenty conditions have a protocol in `backend/protocols.py`; every dish is in `backend/dishes.py` with tags for what it contains. Ten groups (kidney, cancer, pregnancy, children and so on) are never drafted automatically, and neither is anything the reader cannot place.

Typhoid comes from the founder's playbook. The other 19 are drafts from general dietary practice. Until a Registered Dietitian signs one off in the dashboard (Protocols tab), its orders arrive as manual review with a suggested plan. Changing a protocol or one of its dishes cancels the sign-off.

Comorbidities, medicines and allergies forbid tags, and a forbidden dish is swapped. If a box would lose its staple, or a day its protein, no plan is drafted.

After editing a protocol or dish, run this and commit the result, so the website shows what the kitchen cooks:

```powershell
cd D:\dd\backend
.\.venv\Scripts\python export_protocols.py
```

Prices are in `PACKAGES` in `protocols.py`. `None` shows "Price on request".

## Decisions for a Registered Dietitian to confirm

- All 19 drafted protocols: menus, Red Lists and warning signs.
- The medicine rules: warfarin removes spinach; potassium-sparing tablets remove banana, potato, coconut water and spinach; thyroid tablets remove soy; doxycycline and fluoroquinolones remove paneer.
- Dengue always starts at stage 1, even with no fever.

- A patient starting at stage 2 gets stage 2 on days 1 to 3 and stage 3 on days 4 to 7.
- Diabetic swaps also cover ganji, curd rice, mashed rice and boiled rice. Khichdi, idli and apple puree are left in, with a portion-size alert.
- A diabetic patient on a fluoroquinolone gets tofu instead of paneer.
- A positive Widal alone does not count as typhoid.

## Before going live

- Register with FSSAI, then set `NEXT_PUBLIC_FSSAI_NUMBER`. The page already says "FSSAI Registered".
- Set both WhatsApp numbers. Replace the illustrative photos with your own kitchen's; until then keep `/credits`, which their licences require.
- Check the AI reader against real prescriptions, with consent, before relying on it.
- Serve over HTTPS, encrypt the database disk, and back it up. It holds health data.
- Rate limits and PIN lockout live in memory: run one API process, or move them to Redis. Behind a proxy, start uvicorn with `--proxy-headers` and a trusted `--forwarded-allow-ips`.
- For PostgreSQL: `pip install "psycopg[binary]"`, set `DATABASE_URL`, and add Alembic before changing any table.
