"""Delivery dates and kitchen totals, in Indian time."""
from __future__ import annotations

import datetime as dt
from collections import Counter
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Order
from schemas import DishCount, ModifierCount, PrepLabel, PrepSheet

IST = ZoneInfo("Asia/Kolkata")
LOCK_HOUR = 20  # the next day's count is locked at 8:00 PM
PLAN_DAYS = 7
MODIFIER_LABELS = {"DIABETIC_SWAP": "Diabetic Swap", "LOW_SODIUM": "Low-Sodium"}


def today_ist(now: dt.datetime | None = None) -> dt.date:
    return (now or dt.datetime.now(IST)).astimezone(IST).date()


def first_delivery_date(now: dt.datetime | None = None) -> dt.date:
    now = (now or dt.datetime.now(IST)).astimezone(IST)
    return now.date() + dt.timedelta(days=1 if now.hour < LOCK_HOUR else 2)


def _counts(dishes: Counter[str], names: dict[str, str]) -> list[DishCount]:
    return [DishCount(dish=names[k], portions=n) for k, n in sorted(dishes.items(), key=lambda kv: (-kv[1], kv[0]))]


def build_prep_sheet(db: Session, day: dt.date) -> PrepSheet:
    orders = db.scalars(
        select(Order)
        .where(
            Order.status == "APPROVED",
            Order.start_date <= day,
            Order.start_date > day - dt.timedelta(days=PLAN_DAYS),
        )
        .order_by(Order.reference)
    ).all()
    morning: Counter[str] = Counter()
    evening: Counter[str] = Counter()
    modifiers: Counter[str] = Counter()
    names: dict[str, str] = {}
    labels: list[PrepLabel] = []

    for order in orders:
        number = (day - order.start_date).days + 1
        meals = order.approved_plan[number - 1]
        for dishes, counter in ((meals["morning"], morning), (meals["evening"], evening)):
            for dish in dishes:
                names.setdefault(dish.casefold(), dish)
                counter[dish.casefold()] += 1
        mods = order.draft["kitchen_modifiers"]
        for mod in mods:
            modifiers[MODIFIER_LABELS.get(mod.split(":")[0], mod)] += 1
        if order.draft["sticker_alerts"]:
            modifiers["Antibiotic Sticker"] += 1
        if order.allergies:
            modifiers["Allergy"] += 1
        labels.append(
            PrepLabel(
                reference=order.reference,
                patient_name=order.patient_name,
                day=number,
                stage=meals["stage"],
                stage_label=meals.get("stage_label", ""),
                modifiers=mods,
                sticker_alerts=order.draft["sticker_alerts"],
                allergies=order.allergies,
                dietitian_notes=order.dietitian_notes,
                morning=meals["morning"],
                evening=meals["evening"],
            )
        )

    counted = [ModifierCount(label=k, count=n) for k, n in modifiers.most_common()]
    return PrepSheet(
        date=day,
        patients=len(orders),
        morning=_counts(morning, names),
        evening=_counts(evening, names),
        modifiers=counted,
        modifier_summary=", ".join(f"{m.count}x {m.label}" for m in counted),
        labels=labels,
    )
