# DocDabba MVP

Recovery meals after discharge. A photo of a prescription is read by OpenAI, matched to a plan by fixed Python rules, and cooked only after a Registered Dietitian approves it.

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
