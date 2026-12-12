"""
Choosing a different dish, inside what is safe for this patient. Plain rules: no AI.

A family never composes a meal. For each dish in the approved plan they may pick another of the same kind that is in the
same stage of the same protocol, or is that dish's listed replacement, and that passes every rule the plan itself passed:
the protocol, comorbidities, medicines, allergies, texture and Red Lists. A box keeps its staple and a day keeps its protein.
"""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Choice, Order, OrderOptions
from dates import first_delivery_date
from dishes import BY_NAME, CATEGORY, DISHES, PROTEIN_TAGS, contains
from protocols import PROTOCOLS, Protocol
from rule_engine import red_list_violations
from schemas import DayPlan

MAX_OPTIONS = 5
MAX_CHANGES_A_DAY = 2  # the rules do not count calories, so a day stays close to what was approved
# Side items a family may leave out. Never the main dish of a box, and never the day's only protein.
REMOVABLE = frozenset({"fruit", "drink", "bite"})
BOXES = ("morning", "evening")


class NotAChoice(Exception):
    """The request is outside the safe choices. The message is shown to the person."""


def forbidden(order: Order, protocol: Protocol) -> frozenset[str]:
    banned = set(order.draft.get("forbidden_tags", ())) | protocol.forbid
    if protocol.diabetic:
        banned |= {"high_gi", "sweet"}
    for code in order.extraction.get("also_conditions", ()):
        if code in PROTOCOLS:
            banned |= PROTOCOLS[code].forbid
            if PROTOCOLS[code].diabetic:
                banned |= {"high_gi", "sweet"}
    return frozenset(banned)


def chosen_plan(order: Order, choices: list[Choice], gaps: bool = False) -> list[dict]:
    """
    The approved plan with the family's choices in it. The approved plan itself is never changed.
    A removed dish is an empty string; with gaps=False it is left out, which is what the kitchen cooks.
    """
    plan = [{**d, "morning": list(d["morning"]), "evening": list(d["evening"])} for d in order.approved_plan or []]
    for c in choices:
        box = plan[c.day - 1][c.box] if c.day <= len(plan) else []
        if c.position < len(box):
            box[c.position] = c.chosen
    if not gaps:
        for day in plan:
            for b in BOXES:
                day[b] = [n for n in day[b] if n]
    return plan


def _changed(order: Order, meals: dict, day: int) -> set[tuple[str, int]]:
    base = order.approved_plan[day - 1]
    return {(b, k) for b in BOXES for k, n in enumerate(meals[b]) if n != base[b][k]}


def removable(order: Order, protocol: Optional[Protocol], plan: list[dict], day: int, box: str, position: int) -> bool:
    """True when this side item can be left out today without losing the main dish or the day's protein."""
    if protocol is None:
        return False
    meals = plan[day - 1]
    original = BY_NAME.get(order.approved_plan[day - 1][box][position])
    if original is None or CATEGORY[original.id] not in REMOVABLE or not meals[box][position]:
        return False
    changed = _changed(order, meals, day)
    if len(changed) >= MAX_CHANGES_A_DAY and (box, position) not in changed:
        return False
    left = [n for b in BOXES for k, n in enumerate(meals[b]) if n and (b, k) != (box, position)]
    approved = order.approved_plan[day - 1]
    if _has_protein(approved["morning"] + approved["evening"]) and not _has_protein(left):
        return False
    return len([n for k, n in enumerate(meals[box]) if n and k != position]) >= 1


def options_for(order: Order, protocol: Optional[Protocol], plan: list[dict], day: int, box: str, position: int) -> list[str]:
    """Other dishes this family may have in place of the approved one. Empty when there is no safe choice."""
    if protocol is None:
        return []
    original = BY_NAME.get(order.approved_plan[day - 1][box][position])
    meals = plan[day - 1]
    stage = next((s for s in protocol.stages if s.code == meals["stage"]), None)
    if original is None or stage is None:
        return []  # a dish the dietitian wrote by hand is not ours to replace
    if not meals[box][position]:
        return []  # left out: it can only be brought back
    changed = _changed(order, meals, day)
    if len(changed) >= MAX_CHANGES_A_DAY and (box, position) not in changed:
        return []
    kind, banned = CATEGORY[original.id], forbidden(order, protocol)
    in_stage = [i for menu in stage.menus for part in menu for i in part]
    same_box = {n for k, n in enumerate(meals[box]) if k != position}
    other_box = {n for b in BOXES if b != box for n in meals[b]}
    codes = [protocol, *(PROTOCOLS[c] for c in order.extraction.get("also_conditions", ()) if c in PROTOCOLS)]
    out: list[str] = []
    now = BY_NAME[meals[box][position]]
    for dish_id in dict.fromkeys([now.id, original.id, *original.swaps, *in_stage]):
        dish = DISHES[dish_id]
        if dish_id == now.id:  # what they have now is always listed
            out.append(dish.name)
            continue
        if CATEGORY[dish_id] != kind or dish.texture > stage.texture or dish.tags & banned:
            continue
        if dish.name in same_box or (dish.name in other_box and dish_id != original.id):
            continue
        trial = {b: list(meals[b]) for b in BOXES}
        trial[box][position] = dish.name
        approved = order.approved_plan[day - 1]
        if _has_protein(approved["morning"] + approved["evening"]) and not _has_protein(trial["morning"] + trial["evening"]):
            continue
        test = [DayPlan(day=day, stage=meals["stage"], morning=trial["morning"], evening=trial["evening"])]
        if dish_id != original.id and any(red_list_violations(test, p) for p in codes):
            continue
        out.append(dish.name)
        if len(out) > MAX_OPTIONS:
            break
    return out if len(out) > 1 else []


def _has_protein(names: list[str]) -> bool:
    return any(BY_NAME[n].tags & PROTEIN_TAGS for n in names if n in BY_NAME)


def protocol_of(options: Optional[OrderOptions]) -> Optional[Protocol]:
    return PROTOCOLS.get(options.protocol_code or "") if options and options.swaps_allowed else None


def menu_rows(order: Order, options: Optional[OrderOptions], choices: list[Choice], dates_by_day: dict[int, object], open_days: bool) -> list[dict]:
    """Every day's boxes, with what each dish contains and what may be chosen instead."""
    if not order.approved_plan:
        return []
    plan, protocol, lock = chosen_plan(order, choices, gaps=True), protocol_of(options), first_delivery_date()
    rows = []
    for day, meals in enumerate(plan, start=1):
        date = dates_by_day.get(day)
        locked = date is not None and date < lock
        can = open_days and not locked and (date is not None or not dates_by_day)
        boxes = {}
        for box in BOXES:
            boxes[box] = [
                {
                    "name": name or order.approved_plan[day - 1][box][k],
                    "contains": contains(name or order.approved_plan[day - 1][box][k]),
                    "original": order.approved_plan[day - 1][box][k] if order.approved_plan[day - 1][box][k] != name and name else None,
                    "options": options_for(order, protocol, plan, day, box, k) if can else [],
                    "removable": can and removable(order, protocol, plan, day, box, k),
                    "removed": not name,
                    "restorable": can and not name,
                }
                for k, name in enumerate(meals[box])
            ]
        rows.append({"day": day, "date": date, "locked": locked, "stage": meals["stage"], "stage_label": meals.get("stage_label", ""), **boxes})
    return rows


def choose(db: Session, order: Order, options: Optional[OrderOptions], choices: list[Choice], dates_by_day: dict[int, object],
           day: int, box: str, position: int, name: str, by: str) -> None:
    if options is None or not options.swaps_allowed:
        raise NotAChoice("Your dietitian has fixed this menu. Please message us to ask for a change.")
    if not order.approved_plan or not 1 <= day <= len(order.approved_plan) or position >= len(order.approved_plan[day - 1][box]):
        raise NotAChoice("That dish is not in the plan.")
    date = dates_by_day.get(day)
    if dates_by_day and date is None:
        raise NotAChoice("That day is no longer in the plan.")
    if date is not None and date < first_delivery_date():
        raise NotAChoice("That day is locked. Changes close at 8 PM the evening before.")
    plan, protocol, original = chosen_plan(order, choices, gaps=True), protocol_of(options), order.approved_plan[day - 1][box][position]
    if name == "":
        if not removable(order, protocol, plan, day, box, position):
            raise NotAChoice("This dish cannot be left out: it is the main dish, the day's protein, or the day already has two changes.")
    elif not plan[day - 1][box][position]:
        if name != original:
            raise NotAChoice("Bring the dish back first, then choose another.")
    elif name not in options_for(order, protocol, plan, day, box, position):
        raise NotAChoice("That dish is not one of the safe choices here.")
    row = next((c for c in choices if (c.day, c.box, c.position) == (day, box, position)), None)
    if name == order.approved_plan[day - 1][box][position]:
        if row is not None:
            db.delete(row)
    elif row is None:
        db.add(Choice(order_id=order.id, day=day, box=box, position=position, chosen=name, by=by))
    else:
        row.chosen, row.by = name, by


def reset(db: Session, order: Order, dates_by_day: dict[int, object]) -> None:
    """Back to the approved plan on every day that is not locked."""
    lock = first_delivery_date()
    for c in db.scalars(select(Choice).where(Choice.order_id == order.id)):
        date = dates_by_day.get(c.day)
        if date is None or date >= lock:
            db.delete(c)
