# DocDabba

**Not a Restaurant. A Recovery Diet.**

DocDabba brings traditional Indian *pathya* (recovery) food to people getting better at home: ragi kanji, thin ganji, moong soup, hot water. Food-delivery apps sell biryani at midnight but not the plain food a doctor tells a family to give. Home cooks (ammas) who already know this food cook it, and it arrives at fixed times: 8 AM and 7 PM. A Registered Dietitian checks every plan before anything is cooked. After each delivery, the family gets a short video of how their food was cooked.

> **Stage:** idea-stage startup with a working MVP. No paying customers, clinic tie-ups or FSSAI registration yet. Starting with typhoid, in one town.
>
> **Not medical advice.** The food supports recovery alongside the doctor's treatment. It does not treat or cure anything.

## What's in the product

| For | Page | What it does |
|---|---|---|
| Families | `/` | Home page. Send a prescription photo to start a 7-day plan. |
| Families | `/menu` | Day-by-day menu for 20 conditions, with allergy filters. |
| Families | `/items` | Quick order: single items (ganji, kanji, ragi malt, moong soup, hot-water flask). No prescription needed. |
| Families | `/track` | Track an order with the reference and phone number: pay by UPI, skip days, swap dishes, cancel. |
| Families | `/recipes` | Recipes for every dish, by condition, plus approved family recipes. |
| Families | `/taste` | Ask for a free taste box before booking. |
| Staff | `/admin` | Dashboard: orders, dietitian approval, messages, kitchen sheet, deliveries, cooking videos, protocols, privacy. |

### How an order moves

```
Prescription photo ──► AI reads the words (twice) ──► fixed Python food rules draft a 7-day plan
        │                                                      │
        └── or staff type it in from WhatsApp (no AI) ─────────┘
                                                               ▼
                         Registered Dietitian approves  ──►  family pays (UPI)
                                                               ▼
                    Kitchen sheet (8 PM cut-off) ──► amma cooks ──► rider delivers 8 AM / 7 PM
                                                               ▼
                                         cooking video goes to the family on WhatsApp
```

The AI only copies what is written on the prescription. It never chooses food. Food is chosen by fixed rules (`backend/rule_engine.py`, `protocols.py`, `dishes.py`, `drugs.py`) and a person approves it.

## Tech stack

| Part | Built with |
|---|---|
| Website | Next.js 16, React 19, Tailwind CSS 4, GSAP (motion), lucide icons |
| API | Python 3.12, FastAPI, SQLAlchemy, Pydantic |
| Database | SQLite (PostgreSQL ready via `DATABASE_URL`) |
| Prescription reading | OpenAI vision models (`store=False`, images dropped after reading) |
| Messages | WhatsApp Business Platform (optional; otherwise staff send by hand) |
| Tests | pytest (900+ tests) and TypeScript type checks |

## Quick start (Windows PowerShell)

You need **Python 3.12** and **Node 22**.

**1. API** (first terminal):

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env      # then set ADMIN_PIN (6+ digits); OPENAI_API_KEY only for photo reading
.\.venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

**2. Website** (second terminal):

```powershell
cd frontend
npm install
Copy-Item .env.example .env.local
npm run dev
```

Open http://localhost:3000. The staff dashboard is at http://localhost:3000/admin, and the API docs are at http://localhost:8000/docs.

On macOS or Linux, use `python3.12 -m venv .venv`, `.venv/bin/python` and `cp` instead.

## Tests

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```

```powershell
cd frontend
npm run typecheck
npm run build
```

Both run automatically on every push and pull request (`.github/workflows/ci.yml`).

## Folders

| Folder | What's inside |
|---|---|
| `backend/` | FastAPI server: prescription reading, food rules, orders, payments, kitchen, deliveries, WhatsApp, privacy |
| `frontend/` | Next.js website and staff dashboard |
| `docs/HOW-IT-WORKS.md` | Full technical detail: order flow, staff roles, messages, privacy, things a dietitian must confirm, go-live checklist |
| `docs/startup-context/` | The business: problem, customer, market, model, risks, pitch |
| `docs/*-REVIEW-*.md` | Tech and UX reviews |
| `office/` | Internal team notes, decisions and work logs |
| `launch-kit/` | Posters, films, pitch deck and the scripts that build them (rendered `.mp4` files are not stored in git) |
| `.claude/` | AI assistant team setup used to run the office |

## Configuration

All settings live in `backend/.env` and `frontend/.env.local`. Both have a commented `.env.example` to copy. **Never commit a real `.env` file.** It is already in `.gitignore`.

Important ones:

- `ADMIN_PIN` or `STAFF_ACCOUNTS`: staff sign-in. Use personal accounts as soon as more than one person signs in.
- `OPENAI_API_KEY`: only needed to read prescription photos.
- `UPI_ID`: families see no payment option until this is set.
- `WHATSAPP_TOKEN` and `WHATSAPP_PHONE_NUMBER_ID`: automatic WhatsApp messages. Without them, staff send each message from the dashboard.
- `NEXT_PUBLIC_API_URL`: where the website finds the API.

## Before going live

See the checklist at the end of [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md). In short:

- FSSAI registration.
- A Registered Dietitian signs off every menu.
- Use HTTPS, and encrypt and back up the database (it holds health data).
- A lawyer checks the privacy page (DPDP Act).
- Replace stock photos with your own kitchen's.

## Security and privacy

This app handles health information. Read [SECURITY.md](SECURITY.md) before deploying, and report problems privately, not in a public issue.

## Licence

Copyright © 2026 DocDabba. All rights reserved. This code is shared for review and is not open source. Stock photos are used under the licences listed at `/credits`.
