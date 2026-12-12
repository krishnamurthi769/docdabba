"""
WhatsApp messages to families when something happens to their order.

Every event writes one message to a queue. Without Meta's WhatsApp Business Platform set up, staff send each one with a
single click from the dashboard. With WHATSAPP_TOKEN and WHATSAPP_PHONE_NUMBER_ID in .env, a background worker sends them
automatically as Meta-approved templates. The words are the same either way.

Messages never name an illness, a medicine or a food: they are status updates with a link to the order page.
"""
from __future__ import annotations

import datetime as dt
import logging
import re
import threading
from typing import Optional

import httpx
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import settings
from database import Message, SessionLocal, utcnow

log = logging.getLogger("docdabba.notify")

# Each template is created in Meta's WhatsApp Manager under the name docdabba_<event>, language English, category Utility,
# with exactly this body. {{1}} {{2}} ... are filled in order.
TEMPLATES: dict[str, str] = {
    "plan_received": "Hello {{1}}, we have received your DocDabba booking {{2}}. A dietitian is checking it. We will message you when your 7-day plan is ready.",
    "plan_approved": "Hello {{1}}, your DocDabba 7-day plan {{2}} is ready. Amount: Rs {{3}}. See your menu and pay at {{4}} with your booking reference and this number. Cooking starts after we confirm your payment.",
    "payment_received": "Hello {{1}}, we have received Rs {{2}} for {{3}}. Your first boxes arrive on {{4}}, at 8 AM and 7 PM. You can skip a day or change dishes at {{5}} until 8 PM the evening before.",
    "payment_not_received": "Hello {{1}}, we could not match your payment for {{2}}: {{3}}. Please check it and enter it again at {{4}}.",
    "day_skipped": "Hello {{1}}, {{2}} is skipped for booking {{3}}, as you asked. Your plan now ends on {{4}}.",
    "box_missed": "Hello {{1}}, we are sorry. Your {{2}} box on {{3}} for booking {{4}} could not be delivered: {{5}}. We will call you.",
    "cancelled": "Hello {{1}}, your DocDabba booking {{2}} is cancelled.",
    "cancelled_refund": "Hello {{1}}, your DocDabba booking {{2}} is cancelled. We will return Rs {{3}} to you for the days not served.",
    "refund_sent": "Hello {{1}}, we have returned Rs {{2}} for booking {{3}}. Payment reference: {{4}}.",
    "plan_complete": "Hello {{1}}, your 7 days with DocDabba ({{2}}) are complete. We hope you are feeling stronger. Reply with a few words about the food; it helps us a lot.",
    "taste_requested": "Hello {{1}}, we have your taste box request {{2}} for {{3}}, {{4}}. We will call you to confirm before we cook.",
    "taste_confirmed": "Hello {{1}}, your taste box {{2}} is confirmed for {{3}}, {{4}}. Price: {{5}}, paid at the door.",
    "taste_cancelled": "Hello {{1}}, your taste box {{2}} is cancelled.",
    "cooking_video": "Hello {{1}}, this is how your {{2}} box for {{3}} was cooked today, at home, by our cook: {{4}}",
    "item_requested": "Hello {{1}}, we have your order {{2}} for {{3}}, {{4}}. We will call you to confirm before we cook.",
    "item_confirmed": "Hello {{1}}, your order {{2}} is confirmed for {{3}}, {{4}}. Price: {{5}}, paid at the door.",
    "item_cancelled": "Hello {{1}}, your order {{2}} is cancelled.",
    "taste_delivered": "Hello {{1}}, thank you for trying DocDabba ({{2}}). If someone you know is recovering, see our 7-day plans at {{3}}.",
}
# Events that can happen more than once for one order; the detail keeps each one apart.
REPEATS = {"payment_not_received", "day_skipped", "box_missed", "cooking_video"}
SLOTS = {"morning": "8 AM", "evening": "7 PM"}
_FORBIDDEN_WORDS = re.compile(r"typhoid|dengue|fever|diabet|medicine|tablet|prescription|illness|disease", re.IGNORECASE)
for _name, _text in TEMPLATES.items():
    assert not _FORBIDDEN_WORDS.search(_text), _name


def render(event: str, values: list[str]) -> str:
    text = TEMPLATES[event]
    for n, value in enumerate(values, start=1):
        text = text.replace("{{%d}}" % n, value)
    assert "{{" not in text, (event, values)
    return text


def day(d: dt.date) -> str:
    return f"{d:%a} {d.day} {d:%b}"


def money(n: int) -> str:
    return f"{n:,}"


def first_name(full: str) -> str:
    return full.split()[0]


def track_link() -> str:
    return f"{settings.SITE_URL}/track"


def queue(db: Session, event: str, phone: str, values: list[str], *, order_id: str | None = None, taste_id: int | None = None, detail: str = "") -> None:
    """Adds a message once. The same event for the same order is never queued twice."""
    subject = order_id or f"taste-{taste_id}"
    key = f"{event}:{subject}:{detail if event in REPEATS else ''}"
    if db.scalar(select(Message.id).where(Message.key == key)) is not None:
        return
    values = [str(v).replace("\n", " ").strip()[:120] for v in values]
    db.add(Message(
        key=key, event=event, order_id=order_id, taste_id=taste_id, phone=phone, body=render(event, values), params=values,
        state="PENDING", channel="auto" if automatic() else "manual",
    ))


def automatic() -> bool:
    return bool(settings.WHATSAPP_TOKEN and settings.WHATSAPP_PHONE_NUMBER_ID)


# --------------------------------------------------------------------------- automatic sending
def send_one(client: httpx.Client, m: Message) -> None:
    base = (settings.WHATSAPP_API_BASE or "https://graph.facebook.com").rstrip("/")
    url = f"{base}/{settings.WHATSAPP_API_VERSION}/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
    payload = {
        "messaging_product": "whatsapp", "to": m.phone.lstrip("+"), "type": "template",
        "template": {
            "name": f"docdabba_{m.event}", "language": {"code": settings.WHATSAPP_TEMPLATE_LANGUAGE},
            "components": [{"type": "body", "parameters": [{"type": "text", "text": v} for v in m.params]}],
        },
    }
    r = client.post(url, json=payload, headers={"Authorization": f"Bearer {settings.WHATSAPP_TOKEN}"})
    if r.status_code == 200:
        m.state, m.sent_at, m.error, m.by = "SENT", utcnow(), "", "automatic"
        return
    # Keep only Meta's error code and short title, never the token or the message text.
    try:
        err = r.json().get("error", {})
        reason = f"{err.get('code', r.status_code)}: {str(err.get('error_user_title') or err.get('type') or '')[:60]}"
    except ValueError:
        reason = str(r.status_code)
    m.attempts += 1
    m.error = reason
    if m.attempts >= 3 or r.status_code in (400, 401, 403, 404):
        m.state = "FAILED"  # staff can still send it by hand


def send_pending(db: Session, client: Optional[httpx.Client] = None) -> int:
    if not automatic():
        return 0
    rows = db.scalars(select(Message).where(Message.state == "PENDING", Message.channel == "auto").order_by(Message.id).limit(50)).all()
    own = client is None
    client = client or httpx.Client(timeout=20)
    sent = 0
    try:
        for m in rows:
            try:
                send_one(client, m)
            except httpx.HTTPError as exc:
                m.attempts += 1
                m.error = type(exc).__name__
                if m.attempts >= 3:
                    m.state = "FAILED"
            sent += m.state == "SENT"
            db.commit()
    finally:
        if own:
            client.close()
    return sent


_stop = threading.Event()


def worker() -> None:
    """Sends queued messages every 20 seconds while the server runs."""
    while not _stop.wait(20):
        if not automatic():
            continue
        try:
            with SessionLocal() as db:
                send_pending(db)
        except Exception as exc:  # never stop the server over a message
            log.error("sending messages failed: %s", type(exc).__name__)


def start() -> None:
    _stop.clear()
    threading.Thread(target=worker, name="whatsapp", daemon=True).start()


def stop() -> None:
    _stop.set()


def mark(db: Session, m: Message, state: str, by: str) -> None:
    if m.state not in ("PENDING", "FAILED"):
        raise ValueError("This message is already done.")
    m.state, m.by = state, by
    if state == "SENT":
        m.sent_at = utcnow()


def save(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:  # two requests queued the same message
        db.rollback()
