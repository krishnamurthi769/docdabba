"""
What happens after a dietitian approves: payment, the seven delivery days, skips, cancellation, refunds, deliveries.

Two rules hold everywhere. Nothing is cooked until staff confirm the money arrived. A day that is already locked (8 PM the
evening before) never changes, whatever is skipped, resumed or cancelled later.
"""
from __future__ import annotations

import datetime as dt
import re
from collections.abc import Collection, Iterable
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import quote, urlencode

import segno
from sqlalchemy import select
from sqlalchemy.orm import Session

import settings
from choices import chosen_plan
from database import Billing, Cancellation, Choice, DayAddress, Delivery, Extra, Order, OrderOptions, Skip, utcnow
from dates import PLAN_DAYS, first_delivery_date, today_ist
from protocols import PACKAGES

MAX_SKIPS = 7
LONG_PAUSE_DAYS = 3  # more days off than this in a row and the dietitian must look again
STALE_DAYS = 3  # paid this long after approval and the dietitian must look again
UPI_ID = re.compile(r"[A-Za-z0-9._\-]{2,64}@[A-Za-z][A-Za-z0-9]{1,31}")


class NotAllowed(Exception):
    """The request breaks a rule. The message is shown to the person."""


@dataclass
class Extras:
    """Everything stored beside one order."""

    order: Order
    billing: Optional[Billing] = None
    skips: list[Skip] = field(default_factory=list)
    cancellation: Optional[Cancellation] = None
    deliveries: dict[tuple[dt.date, str], Delivery] = field(default_factory=dict)
    options: Optional[OrderOptions] = None
    choices: list[Choice] = field(default_factory=list)
    extras: list[Extra] = field(default_factory=list)
    addresses: list[DayAddress] = field(default_factory=list)

    @property
    def paid(self) -> bool:
        return self.billing is not None and self.billing.state == "PAID"


def load(db: Session, orders: Iterable[Order]) -> dict[str, Extras]:
    out = {o.id: Extras(o) for o in orders}
    if not out:
        return out
    ids = list(out)
    for row in db.scalars(select(Billing).where(Billing.order_id.in_(ids))):
        out[row.order_id].billing = row
    for row in db.scalars(select(Skip).where(Skip.order_id.in_(ids)).order_by(Skip.date)):
        out[row.order_id].skips.append(row)
    for row in db.scalars(select(Cancellation).where(Cancellation.order_id.in_(ids))):
        out[row.order_id].cancellation = row
    for row in db.scalars(select(Delivery).where(Delivery.order_id.in_(ids))):
        out[row.order_id].deliveries[row.date, row.box] = row
    for row in db.scalars(select(OrderOptions).where(OrderOptions.order_id.in_(ids))):
        out[row.order_id].options = row
    for row in db.scalars(select(Choice).where(Choice.order_id.in_(ids))):
        out[row.order_id].choices.append(row)
    for row in db.scalars(select(Extra).where(Extra.order_id.in_(ids)).order_by(Extra.id)):
        out[row.order_id].extras.append(row)
    for row in db.scalars(select(DayAddress).where(DayAddress.order_id.in_(ids))):
        out[row.order_id].addresses.append(row)
    return out


def one(db: Session, order: Order) -> Extras:
    return load(db, [order])[order.id]


# --------------------------------------------------------------------------- days
def service_days(start: Optional[dt.date], skipped: Collection[dt.date]) -> list[dt.date]:
    """The seven dates on which food goes out."""
    if start is None:
        return []
    days: list[dt.date] = []
    day = start
    while len(days) < PLAN_DAYS:
        if day not in skipped:
            days.append(day)
        day += dt.timedelta(days=1)
    return days


def days_of(x: Extras) -> list[dt.date]:
    """Service days that still stand: a cancellation removes the days from its date onward."""
    days = service_days(x.order.start_date, {s.date for s in x.skips})
    return [d for d in days if x.cancellation is None or d < x.cancellation.from_date]


def dates_by_day(x: Extras) -> dict[int, dt.date]:
    """Plan day -> date. Empty before payment, when dates are not fixed yet."""
    return dict(enumerate(days_of(x), start=1)) if x.paid else {}


def meals(x: Extras) -> list[dict]:
    """What is really cooked: the approved plan with the family's safe choices and paid extras."""
    plan = chosen_plan(x.order, x.choices)
    for e in x.extras:
        if e.day <= len(plan):
            plan[e.day - 1][e.box].append(f"Extra: {e.item}")
    return plan


def address_on(x: Extras, day: dt.date) -> str:
    return next((a.address for a in x.addresses if a.date == day), x.order.address)


def to_collect(x: Extras, day_number: int) -> int:
    """Rupees for extras on this plan day, paid at the door."""
    return sum(e.price for e in x.extras if e.day == day_number)


def can_add_caregiver(x: Extras) -> bool:
    return x.cancellation is None and state(x) in ("PAY", "CHECKING", "SCHEDULED", "ACTIVE")


def can_choose(x: Extras) -> bool:
    return bool(x.options and x.options.swaps_allowed and x.cancellation is None and state(x) in ("PAY", "CHECKING", "SCHEDULED", "ACTIVE"))


def state(x: Extras) -> str:
    if x.cancellation is not None:
        return "CANCELLED"
    if x.order.status != "APPROVED":
        return "REVIEW"
    if x.billing is None or x.billing.state == "DUE":
        return "PAY"
    if x.billing.state == "CLAIMED":
        return "CHECKING"
    days = days_of(x)
    today = today_ist()
    if not days or today > days[-1]:
        return "DONE"
    return "SCHEDULED" if today < days[0] else "ACTIVE"


def longest_pause(x: Extras) -> int:
    best = run = 0
    last: Optional[dt.date] = None
    for d in sorted(s.date for s in x.skips):
        run = run + 1 if last and (d - last).days == 1 else 1
        best, last = max(best, run), d
    return best


def on_day(db: Session, day: dt.date) -> list[tuple[Extras, int]]:
    """(order, day number) for every order that is cooked on this date."""
    orders = db.scalars(
        select(Order)
        .join(Billing, Billing.order_id == Order.id)
        .where(
            Order.status == "APPROVED", Billing.state == "PAID", Order.start_date <= day,
            Order.start_date > day - dt.timedelta(days=PLAN_DAYS + MAX_SKIPS),
        )
        .order_by(Order.reference)
    ).all()
    out = []
    for x in load(db, orders).values():
        days = days_of(x)
        if day in days:
            out.append((x, days.index(day) + 1))
    return out


# --------------------------------------------------------------------------- changes
def open_billing(db: Session, order: Order, amount: int) -> None:
    db.add(Billing(order_id=order.id, amount=amount, state="DUE"))


def listed_price(order: Order) -> Optional[int]:
    return PACKAGES[order.plan_code][1]


def ensure_billing(db: Session, x: Extras) -> Optional[Billing]:
    """Orders approved before payments existed get a bill at the listed price."""
    if x.billing is None and x.order.status == "APPROVED" and x.cancellation is None:
        price = listed_price(x.order)
        x.billing = Billing(order_id=x.order.id, amount=price or 0, state="DUE")
        db.add(x.billing)
        db.flush()
    return x.billing


def claim(x: Extras, utr: str) -> None:
    if x.cancellation is not None:
        raise NotAllowed("This order was cancelled, so there is nothing to pay.")
    if x.billing is None or x.billing.state != "DUE" or x.billing.amount <= 0:
        raise NotAllowed("There is no payment due on this order.")
    x.billing.state, x.billing.utr, x.billing.claimed_at, x.billing.note = "CLAIMED", utr, utcnow(), ""


def confirm_payment(x: Extras, by: str, method: str, reference: str) -> None:
    b = x.billing
    if b is None or b.amount <= 0:
        raise NotAllowed("Set the amount first.")
    if b.state == "PAID":
        raise NotAllowed("This payment is already confirmed.")
    if x.cancellation is not None and b.state != "CLAIMED":
        raise NotAllowed("This order was cancelled.")
    b.state, b.method, b.confirmed_by, b.confirmed_at, b.note = "PAID", method, by, utcnow(), ""
    if reference:
        b.utr = reference
    if x.cancellation is None:
        # Food starts on the planned day, or on the first day that is still unlocked.
        x.order.start_date = max(x.order.start_date, first_delivery_date())


def reject_payment(x: Extras, note: str) -> None:
    if x.billing is None or x.billing.state != "CLAIMED":
        raise NotAllowed("There is no payment waiting to be checked.")
    x.billing.state, x.billing.note = "DUE", note


def skip(db: Session, x: Extras, day: dt.date, by: str) -> None:
    _running(x)
    if day not in days_of(x):
        raise NotAllowed("There is no delivery on that day.")
    if day < first_delivery_date():
        raise NotAllowed("That day is locked. Changes close at 8 PM the evening before.")
    if len(x.skips) >= MAX_SKIPS:
        raise NotAllowed(f"Up to {MAX_SKIPS} days can be skipped. Please call us to change more.")
    db.add(Skip(order_id=x.order.id, date=day, by=by))


def resume(db: Session, x: Extras, day: dt.date) -> None:
    _running(x)
    row = next((s for s in x.skips if s.date == day), None)
    if row is None:
        raise NotAllowed("That day is not skipped.")
    if day < first_delivery_date():
        raise NotAllowed("That day is locked. Changes close at 8 PM the evening before.")
    db.delete(row)


def _running(x: Extras) -> None:
    if x.cancellation is not None:
        raise NotAllowed("This order was cancelled.")
    if not x.paid or state(x) == "DONE":
        raise NotAllowed("Days can be changed only while a paid plan is running.")


def cancel(db: Session, x: Extras, by: str, reason: str) -> None:
    if x.cancellation is not None:
        raise NotAllowed("This order is already cancelled.")
    if state(x) == "DONE":
        raise NotAllowed("All seven days are over.")
    from_date = first_delivery_date()
    if x.paid and not [d for d in days_of(x) if d >= from_date]:
        raise NotAllowed("Every remaining day is already locked, so there is nothing left to cancel.")
    if not x.paid and x.order.start_date is not None:
        # Nothing was ever cooked, so no day stands, even if the money turns up later.
        from_date = min(from_date, x.order.start_date)
    x.cancellation = Cancellation(order_id=x.order.id, from_date=from_date, by=by, reason=reason)
    db.add(x.cancellation)


def refund_due(x: Extras) -> int:
    """Whole rupees for the days not served. Zero once recorded as returned."""
    if x.cancellation is None or not x.paid or x.billing.refunded_at is not None:
        return 0
    return refund_amount(x)


def refund_amount(x: Extras) -> int:
    return share(x.billing.amount, PLAN_DAYS - len(days_of(x)))


def share(amount: int, days: int) -> int:
    """Money for this many of the seven days, to the nearest rupee."""
    return (2 * amount * days + PLAN_DAYS) // (2 * PLAN_DAYS)


def refund_if_cancelled_now(x: Extras) -> int:
    if not x.paid or x.cancellation is not None:
        return 0
    lock = first_delivery_date()
    return share(x.billing.amount, len([d for d in days_of(x) if d >= lock]))


def warnings(x: Extras) -> list[str]:
    """What a dietitian or manager should look at before the next box goes out."""
    out = []
    b = x.billing
    if x.paid and x.cancellation is None and x.order.approved_at and (b.confirmed_at.date() - x.order.approved_at.date()).days >= STALE_DAYS:
        out.append("Payment came several days after approval. Check that the starting stage still fits the patient.")
    if x.cancellation is None and longest_pause(x) > LONG_PAUSE_DAYS:
        out.append(f"{longest_pause(x)} days are skipped in a row. Check the stage before deliveries restart.")
    missed = sum(d.state == "MISSED" for d in x.deliveries.values())
    if missed:
        out.append(f"{missed} {'box was' if missed == 1 else 'boxes were'} not delivered.")
    return out


def record_refund(x: Extras, by: str, reference: str) -> None:
    amount = refund_due(x)
    if not amount:
        raise NotAllowed("No refund is due on this order.")
    x.billing.refund_amount, x.billing.refund_ref, x.billing.refunded_by, x.billing.refunded_at = amount, reference, by, utcnow()


def mark_delivery(db: Session, x: Extras, day: dt.date, box: str, result: Optional[str], note: str, by: str) -> None:
    if not x.paid or day not in days_of(x):
        raise NotAllowed("This order has no delivery on that day.")
    if day > today_ist():
        raise NotAllowed("A future delivery cannot be marked.")
    row = x.deliveries.get((day, box))
    if result is None:
        if row is not None:
            db.delete(row)
        return
    if row is None:
        db.add(Delivery(order_id=x.order.id, date=day, box=box, state=result, note=note, by=by))
    else:
        row.state, row.note, row.by, row.at = result, note, by, utcnow()


# --------------------------------------------------------------------------- paying
def upi_ready() -> bool:
    return bool(UPI_ID.fullmatch(settings.UPI_ID))


def upi_link(amount: int, reference: str) -> str:
    """Only the amount and the booking reference. Nothing about the patient or the illness."""
    query = {"pa": settings.UPI_ID, "pn": settings.UPI_NAME, "am": f"{amount}.00", "cu": "INR", "tn": reference}
    return "upi://pay?" + urlencode(query, quote_via=quote, safe="@")


def upi_qr(link: str) -> str:
    return segno.make(link, error="m", micro=False).svg_data_uri(scale=6, border=4, dark="#080808", light="#ffffff")


def service_rows(x: Extras) -> list[dict]:
    """The calendar a family or the dashboard sees: service days and skipped days in order."""
    if x.order.start_date is None or not x.order.approved_plan:
        return []
    lock, days, plan = first_delivery_date(), days_of(x), meals(x)
    rows = []
    for n, day in enumerate(days):
        today = plan[n]
        boxes = {b: x.deliveries.get((day, b)) for b in ("morning", "evening")}
        rows.append({
            "date": day, "day": n + 1, "skipped": False, "locked": day < lock, "stage": today["stage"], "stage_label": today.get("stage_label", ""),
            "morning": today["morning"], "evening": today["evening"],
            **{f"{b}_state": d.state if d else None for b, d in boxes.items()},
        })
    for s in x.skips:
        rows.append({"date": s.date, "day": None, "skipped": True, "locked": s.date < lock, "stage": None, "stage_label": "", "morning": [], "evening": [],
                     "morning_state": None, "evening_state": None})
    return sorted(rows, key=lambda r: r["date"])
