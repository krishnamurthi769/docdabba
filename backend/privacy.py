"""
Deleting what we no longer need, and what a family asks us to delete.

An erased order leaves one ledger line for the accounts: reference, money and dates. No name, phone, address, illness,
medicine or food. Nothing here can run while food is owed or money is unsettled.
"""
from __future__ import annotations

import datetime as dt
import logging
from typing import Optional

from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

import fulfilment
import settings
from database import (
    IS_SQLITE, Billing, Cancellation, Choice, CookingHelp, DataRequest, DayAddress, Delivery, Erasure, Extra, FamilyRecipe, Message, Order, OrderOptions, Skip, TasteItems, TasteOrder, TastingBox, engine, utcnow,
)
from dates import today_ist

log = logging.getLogger("docdabba.privacy")
OWNED = (Billing, Skip, Cancellation, Delivery, Choice, OrderOptions, DataRequest, Message, Extra, DayAddress)


def why_not_yet(x: fulfilment.Extras) -> Optional[str]:
    """None when the record can be erased now."""
    state, b = fulfilment.state(x), x.billing
    if b is not None and b.state == "CLAIMED":
        return "We are still checking a payment on this order. It can be deleted after that."
    if state in ("SCHEDULED", "ACTIVE"):
        return "Meals are still due. Cancel the order first, then delete the record."
    if fulfilment.refund_due(x) > 0:
        return "A refund is still due. It can be deleted after the money is returned."
    if state == "CANCELLED" and any(d >= today_ist() for d in fulfilment.days_of(x)):
        return "A locked day is still to be delivered. It can be deleted after that."
    return None


def erase(db: Session, x: fulfilment.Extras, by: str, reason: str) -> None:
    blocked = why_not_yet(x)
    if blocked:
        raise fulfilment.NotAllowed(blocked)
    b, paid = x.billing, x.paid
    db.add(Erasure(
        reference=x.order.reference, by=by, reason=reason[:60],
        amount=b.amount if paid else None, method=b.method if paid else "", paid_at=b.confirmed_at if paid else None, utr=b.utr if paid else "",
        refund_amount=b.refund_amount if paid else None, refund_ref=b.refund_ref if paid else "",
    ))
    for table in OWNED:
        db.execute(delete(table).where(table.order_id == x.order.id))
    db.execute(delete(Order).where(Order.id == x.order.id))
    db.commit()
    flush_to_disk()


def flush_to_disk() -> None:
    """SQLite keeps old pages in its write-ahead log. Empty it, so erased text is not left beside the database."""
    if not IS_SQLITE:
        return
    try:
        with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
            c.execute(text("PRAGMA wal_checkpoint(TRUNCATE)"))
    except Exception as exc:  # another reader is busy: the next erasure or restart does it
        log.warning("write-ahead log not emptied yet: %s", type(exc).__name__)


def ended_on(x: fulfilment.Extras) -> Optional[dt.date]:
    """When the order stopped needing our attention. None while it is live."""
    if why_not_yet(x) is not None:
        return None
    o = x.order
    days = fulfilment.days_of(x)
    if x.cancellation is not None:
        return max([x.cancellation.at.date(), *days])
    if fulfilment.state(x) == "DONE":
        return days[-1]
    return (o.approved_at or o.confirmed_at or o.created_at).date()  # never paid, or never approved


def apply_retention(db: Session) -> int:
    """Erase orders that ended more than RETENTION_DAYS ago, and old clinic enquiries."""
    cutoff = today_ist() - dt.timedelta(days=settings.RETENTION_DAYS)
    oldest = utcnow() - dt.timedelta(days=settings.RETENTION_DAYS)
    old = db.scalars(select(Order).where(Order.status != "SCANNED", Order.created_at < oldest)).all()
    count = 0
    for x in fulfilment.load(db, old).values():
        end = ended_on(x)
        if end is not None and end < cutoff:
            erase(db, x, "automatic", "kept long enough")
            count += 1
    db.execute(delete(TastingBox).where(TastingBox.created_at < utcnow() - dt.timedelta(days=settings.ENQUIRY_RETENTION_DAYS)))
    old_taste = select(TasteOrder.id).where(TasteOrder.date < cutoff)
    db.execute(delete(Message).where(Message.taste_id.in_(old_taste)))
    db.execute(delete(TasteItems).where(TasteItems.taste_id.in_(old_taste)))
    db.execute(delete(TasteOrder).where(TasteOrder.date < cutoff))
    db.execute(delete(Message).where(Message.created_at < oldest, Message.state != "PENDING"))
    db.execute(delete(CookingHelp).where(CookingHelp.created_at < oldest))
    db.execute(delete(FamilyRecipe).where(FamilyRecipe.created_at < oldest, FamilyRecipe.state != "APPROVED"))
    db.commit()
    return count


def export(x: fulfilment.Extras, choices: list[Choice]) -> dict:
    """Everything held about one order, for a family that asks for a copy."""
    o, b, c = x.order, x.billing, x.cancellation
    return {
        "reference": o.reference, "name": o.patient_name, "phone": o.phone, "address": o.address, "allergies": o.allergies, "plan": o.plan_code,
        "consent": {"text": o.consent_text, "given_at": str(o.consent_at)}, "read_from_document": o.extraction, "suggested": o.draft,
        "approved_plan": o.approved_plan, "approved_by": o.approved_by, "dietitian_notes": o.dietitian_notes, "start_date": str(o.start_date or ""),
        "payment": {"amount": b.amount, "state": b.state, "utr": b.utr, "refund": b.refund_amount} if b else None,
        "skipped_days": [str(s.date) for s in x.skips],
        "cancelled": {"from": str(c.from_date), "reason": c.reason} if c else None,
        "deliveries": [{"date": str(d.date), "box": d.box, "state": d.state, "note": d.note} for d in x.deliveries.values()],
        "dish_choices": [{"day": ch.day, "box": ch.box, "dish": ch.chosen} for ch in choices],
    }
