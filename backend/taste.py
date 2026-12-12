"""
The taste box: one box of our everyday cooking, for a family to try before booking a plan. It is a sample, not a diet plan,
so the menu is fixed, mild and the same for everyone. Staff call to confirm every one before it is cooked.
"""
from __future__ import annotations

import datetime as dt
import re
import secrets

from sqlalchemy import func, select
from sqlalchemy.orm import Session

import settings
from database import TasteItems, TasteOrder, utcnow
from dates import first_delivery_date
from dishes import BY_NAME, allergen_tags, contains

# Soft, mild dishes that sit in most of our recovery stages. No milk, wheat, nuts, soy or sesame.
MENU = (
    "Soft moong dal khichdi",
    "Warm moong dal soup (jeera, coriander)",
    "Steamed pumpkin and carrot mash",
    "Soft ripe papaya",
)
assert all(name in BY_NAME for name in MENU)
SLOTS = {"morning": "8:00 AM", "evening": "7:00 PM"}
BOOK_AHEAD_DAYS = 14
ONE_PER_PHONE_DAYS = 30


# Single items: simple, mild things a family can order without a plan or a prescription. Not a diet plan.
ITEMS = {
    "ganji": "Thin ganji (rice water)",
    "kanji_moong": "Thin rice and moong kanji",
    "ragi_malt": "Thin ragi malt, unsweetened",
    "moong_soup": "Warm moong dal soup (jeera, coriander)",
    "hot_water": "Hot water flask, 1 litre",
}
assert all(name in BY_NAME for code, name in ITEMS.items() if code != "hot_water")
MAX_QUANTITY = 4


class NotPossible(Exception):
    """Shown to the family as it is."""


def menu() -> list[dict]:
    return [{"name": n, "contains": contains(n)} for n in MENU]


def clashes(allergies: str) -> list[str]:
    """Dishes in the box that contain something the family says they are allergic to."""
    banned = allergen_tags(allergies)
    return [n for n in MENU if BY_NAME[n].tags & banned]


def dates_open() -> list[dt.date]:
    first = first_delivery_date()
    return [first + dt.timedelta(days=i) for i in range(BOOK_AHEAD_DAYS)]


def new_reference(db: Session, prefix: str = "TB") -> str:
    alphabet = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
    while True:
        ref = f"{prefix}-" + "".join(secrets.choice(alphabet) for _ in range(6))
        if db.scalar(select(TasteOrder.id).where(TasteOrder.reference == ref)) is None:
            return ref


def book(db: Session, name: str, phone: str, address: str, allergies: str, day: dt.date, slot: str) -> TasteOrder:
    if day not in dates_open():
        raise NotPossible("Choose a date from the list. The next day's cooking is fixed at 8 PM.")
    bad = clashes(allergies)
    if bad:
        raise NotPossible(f"The taste box has {', '.join(bad).lower()}, which you said you are allergic to. Please message us instead.")
    recent = db.scalar(
        select(func.count()).select_from(TasteOrder)
        .where(TasteOrder.phone == phone, TasteOrder.state != "CANCELLED", TasteOrder.created_at > utcnow() - dt.timedelta(days=ONE_PER_PHONE_DAYS))
    )
    if recent:
        raise NotPossible("This number already has a taste box this month. To eat with us again, book a plan.")
    order = TasteOrder(
        reference=new_reference(db), name=name, phone=phone, address=address, allergies=allergies, date=day, slot=slot,
        amount=settings.TASTE_BOX_PRICE, state="NEW",
    )
    db.add(order)
    db.commit()
    return order


MOVES = {
    "confirm": ({"NEW"}, "CONFIRMED"),
    "deliver": ({"CONFIRMED"}, "DELIVERED"),
    "miss": ({"CONFIRMED"}, "MISSED"),
    "cancel": ({"NEW", "CONFIRMED"}, "CANCELLED"),
    "reopen": ({"DELIVERED", "MISSED"}, "CONFIRMED"),
}


def move(order: TasteOrder, action: str, note: str, by: str) -> None:
    allowed, target = MOVES[action]
    if order.state not in allowed:
        raise NotPossible(f"A box that is {order.state.lower()} cannot be changed that way.")
    if action in ("deliver", "miss") and order.date > first_delivery_date() - dt.timedelta(days=1):
        raise NotPossible("A box can be marked only on its delivery day or after.")
    if action in ("miss", "cancel") and not note.strip():
        raise NotPossible("Write the reason.")
    order.state, order.by, order.note = target, by, note.strip() or order.note


def can_cancel(order: TasteOrder) -> bool:
    return order.state in ("NEW", "CONFIRMED") and order.date >= first_delivery_date()


def cancel_by_family(order: TasteOrder, reason: str) -> None:
    if not can_cancel(order):
        raise NotPossible("This taste box can no longer be cancelled. The next day's cooking is fixed at 8 PM.")
    move(order, "cancel", f"Cancelled by the family. {reason}".strip(), "family")


def cooking(db: Session, day: dt.date) -> list[TasteOrder]:
    return list(db.scalars(select(TasteOrder).where(TasteOrder.date == day, TasteOrder.state.in_(("CONFIRMED", "DELIVERED", "MISSED"))).order_by(TasteOrder.reference)))


def plain_phone(text: str) -> str:
    return re.sub(r"\D", "", text)


# --------------------------------------------------------------------------- single items
def is_items(order: TasteOrder) -> bool:
    return order.reference.startswith("IT-")


def item_menu() -> list[dict]:
    return [{"code": c, "name": n, "contains": contains(n) if n in BY_NAME else [], "price": settings.ITEM_PRICES.get(c)} for c, n in ITEMS.items()]


def items_of(order: TasteOrder) -> list[tuple[str, int]]:
    """[(dish name, quantity)] for a single-item order; the fixed menu, one each, for a taste box."""
    if not is_items(order):
        return [(n, 1) for n in MENU]
    from sqlalchemy.orm import object_session

    row = object_session(order).get(TasteItems, order.id)
    return [(ITEMS[c], q) for c, q in (row.items if row else [])]


def lines(order: TasteOrder) -> list[str]:
    return [f"{q} x {n}" if q > 1 else n for n, q in items_of(order)]


def book_items(db: Session, name: str, phone: str, address: str, allergies: str, day: dt.date, slot: str, chosen: dict[str, int]) -> TasteOrder:
    chosen = {c: q for c, q in chosen.items() if q}
    if not chosen:
        raise NotPossible("Choose at least one item.")
    if any(c not in ITEMS for c in chosen) or any(not 1 <= q <= MAX_QUANTITY for q in chosen.values()):
        raise NotPossible(f"Choose from the list, up to {MAX_QUANTITY} of each.")
    if day not in dates_open():
        raise NotPossible("Choose a date from the list. The next day's cooking is fixed at 8 PM.")
    banned = allergen_tags(allergies)
    bad = [ITEMS[c] for c in chosen if ITEMS[c] in BY_NAME and BY_NAME[ITEMS[c]].tags & banned]
    if bad:
        raise NotPossible(f"{', '.join(bad)} has something you said you are allergic to. Please message us instead.")
    clash = db.scalar(
        select(func.count()).select_from(TasteOrder)
        .where(TasteOrder.phone == phone, TasteOrder.date == day, TasteOrder.slot == slot, TasteOrder.state != "CANCELLED", TasteOrder.reference.like("IT-%"))
    )
    if clash:
        raise NotPossible("This number already has an order for that time. Message us to change it.")
    prices = [settings.ITEM_PRICES.get(c) for c in chosen]
    amount = sum(p * chosen[c] for c, p in zip(chosen, prices)) if all(prices) else None
    order = TasteOrder(
        reference=new_reference(db, "IT"), name=name, phone=phone, address=address, allergies=allergies, date=day, slot=slot, amount=amount, state="NEW",
    )
    db.add(order)
    db.flush()
    db.add(TasteItems(taste_id=order.id, items=[[c, q] for c, q in chosen.items()]))
    db.commit()
    return order
