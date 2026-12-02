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
ADMIN_SESSION_SECRET = _env("ADMIN_SESSION_SECRET") or secrets.token_hex(32)
WHATSAPP_NUMBER = re.sub(r"\D", "", _env("WHATSAPP_NUMBER"))
# Where customers pay. Shown only when it looks like a real UPI ID, such as name@bank.
UPI_ID = _env("UPI_ID")
UPI_NAME = _env("UPI_NAME", "DocDabba") or "DocDabba"
SITE_URL = (_env("SITE_URL") or "http://localhost:3000").rstrip("/")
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
