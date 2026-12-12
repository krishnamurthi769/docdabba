"""Recipes for the website, families asking to learn to cook, and family recipes a dietitian reviews before anyone sees them."""
from __future__ import annotations

import re

from dishes import DISHES, allergen_tags, contains
from protocols import PROTOCOLS
from recipes import CLAIMS, R

CLAIM = re.compile(CLAIMS, re.IGNORECASE)
LABELS = {"dairy": "milk", "gluten": "wheat or gluten", "nuts": "nuts", "soy": "soy", "sesame": "sesame"}


def menus_with(dish_id: str) -> list[str]:
    """Conditions whose menus use this dish."""
    return [
        code for code, p in PROTOCOLS.items()
        if any(dish_id in part for s in p.stages for m in s.menus for part in m)
    ]


def site_recipes() -> list[dict]:
    """Every dish with its recipe, for the website. Exported with the protocols."""
    out = []
    for dish_id, rec in R.items():
        d = DISHES[dish_id]
        out.append({
            "id": dish_id, "name": d.name, "minutes": rec.minutes, "ingredients": list(rec.ingredients), "steps": list(rec.steps),
            "serve": rec.serve, "contains": contains(d.name), "conditions": menus_with(dish_id),
        })
    return out


def may_contain(text: str) -> list[str]:
    """Allergens a family recipe seems to contain, read from its words. Shown as a warning, not a promise."""
    return [LABELS[t] for t in sorted(allergen_tags(text)) if t in LABELS]


def claims_in(text: str) -> list[str]:
    return sorted({m.group(0).lower() for m in CLAIM.finditer(text)})
