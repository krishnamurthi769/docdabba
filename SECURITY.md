# Security and privacy

DocDabba stores health information: conditions, medicines, allergies, addresses and phone numbers. Treat every deployment as handling sensitive personal data under India's DPDP Act.

## Reporting a problem

Please **do not open a public issue** for a security problem. Use GitHub's private "Report a vulnerability" button on this repository, or contact the founder directly. We will reply within 7 days.

## Rules for anyone working on this code

- **Never commit secrets.** `.env`, `.env.local`, databases (`*.db`) and `.claude/settings.local.json` are ignored on purpose. Copy the `.env.example` files instead.
- **Never use real patient data** in tests, examples, screenshots or marketing. Use made-up names and numbers such as `9876543210`.
- **The AI never chooses food.** It only copies words from the prescription. Food rules are fixed Python code, and a Registered Dietitian approves every plan.
- Prescription images are read with `store=False` and are not kept. Only the extracted fields are saved.
- Finished orders are erased after `RETENTION_DAYS` (default 90). Database backups are not touched: delete them yourself.

## Before production

- Serve the site and API over HTTPS only.
- Use `STAFF_ACCOUNTS` (personal PINs), not the shared `ADMIN_PIN`.
- Set a long random `ADMIN_SESSION_SECRET`.
- Encrypt the database disk and back it up.
- Run one API process, or move rate limits to Redis.
- Behind a proxy, start uvicorn with `--proxy-headers` and a trusted `--forwarded-allow-ips`.
