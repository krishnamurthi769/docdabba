"""
Paid extras a family can add to a day, and a different address for one day. Plain rules: no AI.

Extras for the patient (coconut water, a fruit bowl, a soup) are offered only when the dish passes every rule the plan
passed: forbidden foods for this patient, texture for the stage, and the Red Lists. A caregiver meal is ordinary home food
for the person looking after the patient, never for the patient. Extras are paid at the door.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Optional

from sqlalchemy.orm import Session

import settings
from choices import BOXES, NotAChoice, chosen_plan, forbidden, protocol_of
from database import DayAddress, Extra, Order, OrderOptions
from dates import first_delivery_date
from dishes import DISHES
from protocols import PROTOCOLS
from rule_engine import red_list_violations
from schemas import DayPlan


@dataclass(frozen=True)
class Kind:
    code: str
    label: str
    for_patient: bool
    candidates: tuple[str, ...] = ()


KINDS = {
    k.code: k for k in (
        Kind("coconut_water", "Tender coconut water", True, ("coconut_water",)),
        Kind("fruit_bowl", "Fruit bowl", True, ("papaya", "apple", "pear", "guava", "orange", "banana")),
        Kind("extra_soup", "Extra soup", True, ("moong_soup", "veg_soup", "lauki_soup", "pumpkin_soup", "drumstick_soup")),
        Kind("caregiver_meal", "Caregiver meal: rice, dal, sabzi and roti, for the person looking after the patient", False),
    )
}
CAREGIVER_LABEL = "Caregiver meal (rice, dal, sabzi, roti), not for the patient"


def price(code: str) -> Optional[int]:
    return settings.EXTRA_PRICES.get(code)


def patient_item(order: Order, options: Optional[OrderOptions], plan: list[dict], day: int, kind: Kind) -> Optional[str]:
    """The dish this patient would get for this extra on this day, or None when nothing is safe."""
    protocol = protocol_of(options)
    if protocol is None:
        return None
    meals = plan[day - 1]
    stage = next((s for s in protocol.stages if s.code == meals["stage"]), None)
    if stage is None:
        return None
    banned = forbidden(order, protocol)
    codes = [protocol, *(PROTOCOLS[c] for c in order.extraction.get("also_conditions", ()) if c in PROTOCOLS)]
    taken = {n for b in BOXES for n in meals[b]}
    for dish_id in kind.candidates:
        dish = DISHES[dish_id]
        if dish.tags & banned or dish.texture > stage.texture or dish.name in taken:
            continue
        test = [DayPlan(day=day, stage=meals["stage"], morning=[dish.name], evening=[dish.name])]
        if any(red_list_violations(test, p) for p in codes):
            continue
        return dish.name
    return None


def offers(order: Order, options: Optional[OrderOptions], choices: list, day: int, open_day: bool) -> list[dict]:
    """Extras this family can add to this day now."""
    if not open_day:
        return []
    plan = chosen_plan(order, choices)
    out = []
    for kind in KINDS.values():
        cost = price(kind.code)
        if cost is None:
            continue  # no price set yet: not offered
        if kind.for_patient:
            item = patient_item(order, options, plan, day, kind)
            if item is None:
                continue
            label = f"{kind.label}: {item}" if kind.code != "coconut_water" else kind.label
        else:
            label = kind.label
        out.append({"kind": kind.code, "label": label, "price": cost})
    return out


def add(db: Session, order: Order, options: Optional[OrderOptions], choices: list, extras: list[Extra], day: int, box: str, code: str,
        date: Optional[dt.date], by: str) -> None:
    kind = KINDS.get(code)
    if kind is None or price(code) is None:
        raise NotAChoice("That extra is not offered.")
    if kind.for_patient and not (options and options.swaps_allowed):
        raise NotAChoice("Your dietitian has fixed this menu, so extras for the patient cannot be added. A caregiver meal can.")
    if date is not None and date < first_delivery_date():
        raise NotAChoice("That day is locked. Changes close at 8 PM the evening before.")
    if any(e.day == day and e.box == box and e.kind == code for e in extras):
        raise NotAChoice("That extra is already in this box.")
    if kind.for_patient:
        item = patient_item(order, options, chosen_plan(order, choices), day, kind)
        if item is None:
            raise NotAChoice("That extra is not safe for this patient on this day.")
    else:
        item = CAREGIVER_LABEL
    db.add(Extra(order_id=order.id, day=day, box=box, kind=code, item=item, price=price(code), by=by))


def remove(db: Session, extras: list[Extra], day: int, box: str, code: str, date: Optional[dt.date]) -> None:
    if date is not None and date < first_delivery_date():
        raise NotAChoice("That day is locked. Changes close at 8 PM the evening before.")
    row = next((e for e in extras if e.day == day and e.box == box and e.kind == code), None)
    if row is None:
        raise NotAChoice("That extra is not in this box.")
    db.delete(row)


def set_address(db: Session, order: Order, addresses: list[DayAddress], date: dt.date, address: Optional[str], by: str) -> None:
    if date < first_delivery_date():
        raise NotAChoice("That day is locked. Changes close at 8 PM the evening before.")
    row = next((a for a in addresses if a.date == date), None)
    if not address:
        if row is not None:
            db.delete(row)
        return
    if row is None:
        db.add(DayAddress(order_id=order.id, date=date, address=address, by=by))
    else:
        row.address, row.by = address, by
