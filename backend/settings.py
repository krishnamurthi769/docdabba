"""Environment settings, read once at start-up."""
from __future__ import annotations

import os
import re
import secrets
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


OPENAI_API_KEY = _env("OPENAI_API_KEY")
OPENAI_MODEL = _env("OPENAI_MODEL") or "gpt-6.2-sol"
# Used only when the main model is withdrawn, busy or failing. Empty means none.
OPENAI_FALLBACK_MODEL = _env("OPENAI_FALLBACK_MODEL", "gpt-6.1-terra")
OPENAI_REASONING_EFFORT = _env("OPENAI_REASONING_EFFORT", "low") or "low"
OPENAI_IMAGE_DETAIL = _env("OPENAI_IMAGE_DETAIL", "high") or "high"
ADMIN_PIN = _env("ADMIN_PIN")
ROLES = ("dietitian", "ops", "kitchen", "rider")


def _accounts(raw: str) -> dict[str, dict[str, str]]:
    """STAFF_ACCOUNTS=Name|role|PIN[|registration no]; Name|role|PIN ...  Keyed by the name in lower case."""
    out: dict[str, dict[str, str]] = {}
    for part in raw.split(";"):
        fields = [f.strip() for f in part.split("|")]
        if len(fields) < 3 or not fields[0]:
            continue
        name, role, pin = fields[:3]
        if role not in ROLES or len(pin) < 6:
            continue  # a weak or mistyped account is left out, never let in
        out[name.casefold()] = {"name": name, "role": role, "pin": pin, "registration_no": fields[3] if len(fields) > 3 else ""}
    return out


# Personal staff accounts. When set, ADMIN_PIN no longer opens the dashboard and only dietitian accounts can approve.
STAFF_ACCOUNTS = _accounts(_env("STAFF_ACCOUNTS"))
ADMIN_SESSION_SECRET = _env("ADMIN_SESSION_SECRET") or secrets.token_hex(32)
WHATSAPP_NUMBER = re.sub(r"\D", "", _env("WHATSAPP_NUMBER"))
# Where customers pay. Shown only when it looks like a real UPI ID, such as name@bank.
UPI_ID = _env("UPI_ID")
UPI_NAME = _env("UPI_NAME", "DocDabba") or "DocDabba"
SITE_URL = (_env("SITE_URL") or "http://localhost:3000").rstrip("/")
# Whole rupees for one taste box, paid at the door. Empty: the family is told the price when we call.
TASTE_BOX_PRICE = int(_env("TASTE_BOX_PRICE")) if _env("TASTE_BOX_PRICE").isdigit() and int(_env("TASTE_BOX_PRICE")) > 0 else None
# WhatsApp Business Platform (Cloud API). Empty: messages wait in the dashboard for staff to send by hand.
WHATSAPP_TOKEN = _env("WHATSAPP_TOKEN")
WHATSAPP_PHONE_NUMBER_ID = _env("WHATSAPP_PHONE_NUMBER_ID")
WHATSAPP_API_VERSION = _env("WHATSAPP_API_VERSION", "v23.0") or "v23.0"
WHATSAPP_TEMPLATE_LANGUAGE = _env("WHATSAPP_TEMPLATE_LANGUAGE", "en") or "en"
WHATSAPP_API_BASE = _env("WHATSAPP_API_BASE")  # for tests only
# Paid extras, in whole rupees, paid at the door. An extra with no price is not offered.
def _price(name: str) -> int | None:
    value = _env(name)
    return int(value) if value.isdigit() and 0 < int(value) <= 5000 else None


EXTRA_PRICES = {
    code: price for code, price in {
        "caregiver_meal": _price("CAREGIVER_MEAL_PRICE"), "coconut_water": _price("COCONUT_WATER_PRICE"),
        "fruit_bowl": _price("FRUIT_BOWL_PRICE"), "extra_soup": _price("EXTRA_SOUP_PRICE"),
    }.items() if price
}
# Single items families can order without a plan, in rupees, paid at the door. Empty: staff tell the price on the call.
ITEM_PRICES = {
    code: price for code, price in {
        "ganji": _price("GANJI_PRICE"), "kanji_moong": _price("KANJI_PRICE"), "ragi_malt": _price("RAGI_MALT_PRICE"),
        "moong_soup": _price("MOONG_SOUP_PRICE"), "hot_water": _price("HOT_WATER_FLASK_PRICE"),
    }.items() if price
}
FAMILY_SESSION_SECONDS = 2 * 60 * 60
CORS_ORIGINS = [o.strip() for o in _env("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]

DATABASE_URL = _env("DATABASE_URL") or "sqlite:///./docdabba.db"
if DATABASE_URL.startswith("sqlite:///./"):
    # Resolve against this folder, so the same file is used wherever the server is started from.
    DATABASE_URL = f"sqlite:///{(BASE_DIR / DATABASE_URL[len('sqlite:///./'):]).as_posix()}"

MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_BODY_BYTES = 30 * 1024 * 1024 + 256 * 1024  # several pages in one scan
MIN_PIN_LENGTH = 6
ADMIN_SESSION_SECONDS = 8 * 60 * 60
# A scan nobody confirms is deleted after this long.
DRAFT_RETENTION_HOURS = 24


def _days(name: str, default: int) -> int:
    value = _env(name)
    return max(30, int(value)) if value.isdigit() else default


# A finished order is erased this many days after it ends. Never under 30, so a typing slip cannot wipe live work.
RETENTION_DAYS = _days("RETENTION_DAYS", 90)
ENQUIRY_RETENTION_DAYS = _days("ENQUIRY_RETENTION_DAYS", 365)
