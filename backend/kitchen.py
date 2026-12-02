"""Delivery dates and kitchen totals, in Indian time."""
from __future__ import annotations

import datetime as dt
from collections import Counter

from sqlalchemy import func, select
from sqlalchemy.orm import Session

import fulfilment
from database import Billing, Cancellation, Order
from dates import IST, LOCK_HOUR, PLAN_DAYS, first_delivery_date, today_ist  # noqa: F401 - used through this module
from schemas import DishCount, ModifierCount, PrepLabel, PrepSheet

MODIFIER_LABELS = {"DIABETIC_SWAP": "Diabetic Swap", "LOW_SODIUM": "Low-Sodium"}


def _counts(dishes: Counter[str], names: dict[str, str]) -> list[DishCount]:
    return [DishCount(dish=names[k], portions=n) for k, n in sorted(dishes.items(), key=lambda kv: (-kv[1], kv[0]))]


def build_prep_sheet(db: Session, day: dt.date) -> PrepSheet:
    cooking = fulfilment.on_day(db, day)
    morning: Counter[str] = Counter()
    evening: Counter[str] = Counter()
    modifiers: Counter[str] = Counter()
    names: dict[str, str] = {}
    labels: list[PrepLabel] = []

    for extras, number in cooking:
        order = extras.order
        meals = fulfilment.meals(extras)[number - 1]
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
        patients=len(cooking),
        morning=_counts(morning, names),
        evening=_counts(evening, names),
        modifiers=counted,
        modifier_summary=", ".join(f"{m.count}x {m.label}" for m in counted),
        labels=labels,
        awaiting_payment=db.scalar(
            select(func.count())
            .select_from(Order)
            .outerjoin(Billing, Billing.order_id == Order.id)
            .outerjoin(Cancellation, Cancellation.order_id == Order.id)
            .where(Order.status == "APPROVED", Cancellation.order_id.is_(None), func.coalesce(Billing.state, "DUE") != "PAID")
        ) or 0,
    )
