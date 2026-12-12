# Working on DocDabba

1. Set up the project with the [README](README.md) quick start.
2. Make a branch: `git switch -c short-description`.
3. Make your change. Keep the words on the site warm, plain and short.
4. Run the checks:
   - `backend`: `.\.venv\Scripts\python -m pytest -q`
   - `frontend`: `npm run typecheck`, then `npm run build`
5. Open a pull request. CI must pass.

## Rules that are never broken

- **No medical claims.** Food supports recovery alongside the doctor's treatment. Never write "cures", "heals" or "recover faster". The tests check the recipes for this.
- **Only a Registered Dietitian approves menus and protocols.** After changing `protocols.py` or `dishes.py`, run `python export_protocols.py` and commit the updated `frontend/lib/protocols.json`.
- **No real patient data**, and no invented numbers or testimonials.
- **Never call DocDabba a tiffin service.**
- **Never commit `.env` files or databases.**

More detail is in [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) and [CLAUDE.md](CLAUDE.md).
