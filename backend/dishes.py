"""
Every dish the kitchen may cook, with what is in it.

`texture`: 0 liquid or puree, 1 soft, 2 normal.
`tags` drive every safety rule: a protocol, a comorbidity, a medicine or an allergy forbids tags, and a dish carrying a
forbidden tag is replaced by the first allowed dish in `swaps`, then by the protocol's fallbacks.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Dish:
    id: str
    name: str
    texture: int
    tags: frozenset[str]
    swaps: tuple[str, ...]


TAGS = {
    # allergens
    "dairy", "gluten", "nuts", "soy", "sesame", "lentil", "rice", "fruit",
    # nutrition and clinical
    "high_gi", "sweet", "high_fibre", "fat", "high_k", "vit_k", "gas", "acidic", "dark_red", "milk", "paneer", "raw",
}

DISHES: dict[str, Dish] = {}


def _d(id: str, name: str, texture: int, tags: str = "", swaps: str = "") -> None:
    found = frozenset(tags.split())
    assert id not in DISHES and found <= TAGS, (id, found - TAGS)
    DISHES[id] = Dish(id, name, texture, found, tuple(swaps.split()))


# --- liquids and purees
_d("jeera_water", "Warm jeera water", 0)
_d("ajwain_water", "Warm ajwain-jeera water", 0)
_d("moong_broth", "Warm moong broth", 0, "lentil", "veg_soup")
_d("moong_soup", "Warm moong dal soup (jeera, coriander)", 0, "lentil", "veg_soup lauki_soup")
_d("veg_soup", "Strained clear carrot and bottle gourd soup", 0, "", "lauki_soup")
_d("lauki_soup", "Smooth bottle gourd (sorekayi) soup", 0, "", "veg_soup")
_d("pumpkin_soup", "Smooth pumpkin soup", 0, "", "lauki_soup")
_d("drumstick_soup", "Strained drumstick (nuggekai) soup", 0, "", "lauki_soup")
_d("barley_water", "Strained barley water", 0, "gluten", "jeera_water")
_d("coconut_water", "Fresh tender coconut water", 0, "high_k", "barley_water jeera_water")
_d("ganji", "Thin ganji (rice water)", 0, "rice high_gi", "thin_daliya moong_broth lauki_soup")
_d("thin_daliya", "Thin strained daliya (broken wheat)", 0, "gluten", "moong_broth lauki_soup")
_d("khichdi_thin", "Thin, watery moong dal khichdi (jeera, rock salt)", 0, "rice lentil", "thin_daliya lauki_soup")
_d("kanji_moong", "Thin rice and moong kanji", 0, "rice lentil", "thin_daliya lauki_soup")
_d("apple", "Stewed peeled apple puree", 0, "fruit", "lauki_soup")
_d("pear", "Stewed peeled pear puree", 0, "fruit", "apple lauki_soup")
_d("buttermilk", "Fresh thin buttermilk (majjige) with roasted jeera", 0, "dairy", "moong_broth jeera_water")
_d("turmeric_milk", "Warm low-fat turmeric milk", 0, "dairy milk", "moong_broth jeera_water")
_d("badam_milk", "Warm low-fat badam milk, unsweetened", 0, "dairy milk nuts", "turmeric_milk moong_broth jeera_water")
_d("ragi_malt", "Thin ragi malt, unsweetened", 0, "high_fibre", "thin_daliya moong_broth")
_d("ragi_milk", "Ragi malt with low-fat milk, unsweetened", 0, "high_fibre dairy milk", "ragi_malt thin_daliya moong_broth")
_d("curd", "Fresh plain curd", 0, "dairy", "moong_broth")

# --- soft
_d("curd_rice", "Watery curd rice", 0, "rice high_gi dairy", "curd_daliya thin_daliya ganji moong_broth")
_d("curd_daliya", "Watery curd with soft daliya (broken wheat)", 0, "gluten dairy", "thin_daliya moong_broth")
_d("upma", "Soft suji upma (mild ginger)", 1, "gluten", "idli khichdi")
_d("idli", "2 soft steamed idlis with thin mild moong dal", 1, "rice lentil", "daliya upma")
_d("idli_plain", "2 soft steamed idlis with smooth pumpkin", 1, "rice lentil", "daliya upma")
_d("daliya", "Soft daliya (broken wheat)", 1, "gluten", "khichdi idli soft_rice")
_d("ghee_daliya", "Soft daliya (broken wheat) with 1/2 tsp ghee", 1, "gluten dairy fat", "daliya khichdi")
_d("khichdi", "Soft moong dal khichdi", 1, "rice lentil", "daliya")
_d("methi_khichdi", "Soft moong khichdi with soaked methi seeds", 1, "rice lentil", "khichdi daliya")
_d("veg_khichdi", "Soft vegetable moong khichdi", 1, "rice lentil", "khichdi daliya")
_d("millet_khichdi", "Soft foxtail millet (navane) moong khichdi", 1, "high_fibre lentil", "khichdi daliya")
_d("soft_rice", "Soft boiled rice", 1, "rice high_gi", "daliya khichdi idli")
_d("mashed_rice", "Soft mashed rice with 1/2 tsp ghee", 1, "rice high_gi dairy fat", "ghee_daliya daliya soft_rice khichdi idli")
_d("ginger_rice", "Soft rice with dry ginger (shunti) and 1/2 tsp ghee", 1, "rice high_gi dairy fat", "ghee_daliya daliya soft_rice khichdi idli")
_d("thick_dal", "Thick moong dal", 1, "lentil", "pumpkin lauki")
_d("banana", "1 ripe banana", 1, "fruit high_gi high_k", "moong_broth apple pear")
_d("papaya", "Soft ripe papaya", 1, "fruit", "pear apple")
_d("potato", "Soft mashed boiled potato", 1, "high_gi high_k", "paneer_mash tofu_mash pumpkin lauki")
_d("paneer_mash", "Soft paneer mash", 1, "dairy paneer", "tofu_mash pumpkin lauki")
_d("tofu_mash", "Soft tofu mash", 1, "soy", "paneer_mash pumpkin lauki")
_d("pumpkin", "Steamed pumpkin and carrot mash", 1, "", "lauki")
_d("lauki", "Soft bottle gourd (sorekayi) with jeera", 1, "", "pumpkin ridge")
_d("ridge", "Soft ridge gourd (heerekai) with jeera", 1, "", "lauki pumpkin")
_d("oats", "Soft oats porridge with low-fat milk, unsweetened", 1, "gluten dairy milk high_fibre", "ragi_malt daliya")
_d("oats_water", "Soft oats porridge in water, unsweetened", 1, "gluten high_fibre", "ragi_malt daliya")

# --- normal
_d("phulka", "2 soft phulkas, no oil", 2, "gluten high_fibre", "jowar daliya")
_d("jowar", "1 soft jowar roti", 2, "high_fibre", "millet_khichdi daliya")
_d("ragi_mudde", "1 small soft ragi mudde", 2, "high_fibre", "millet_khichdi daliya")
_d("beans_palya", "Steamed carrot and beans palya, no coconut", 2, "", "lauki")
_d("palak_dal", "Moong dal with spinach (palak)", 2, "lentil vit_k high_k", "thick_dal")
_d("beet_carrot", "Steamed carrot and beetroot", 2, "dark_red", "beans_palya pumpkin")
_d("sprouts", "Well-steamed moong sprouts", 2, "lentil high_fibre gas", "thick_dal paneer_bhurji")
_d("paneer_bhurji", "Soft paneer with jeera and coriander", 2, "dairy paneer", "tofu_bhurji thick_dal")
_d("tofu_bhurji", "Soft tofu with jeera and coriander", 2, "soy", "paneer_bhurji thick_dal")
_d("guava", "Soft ripe guava, seeds removed", 2, "fruit high_fibre", "papaya pear apple")
_d("orange", "Peeled orange segments", 2, "fruit acidic", "papaya pear apple")
_d("dates", "2 soft dates with ground til (sesame)", 2, "sweet high_gi sesame high_k", "guava papaya pear apple")
_d("til_laddu", "1 small til and jaggery laddu", 2, "sweet high_gi sesame", "dates badam papaya pear apple")
_d("badam", "5 soaked peeled almonds", 2, "nuts", "papaya pear apple")

for _dish in DISHES.values():
    assert all(s in DISHES and s != _dish.id for s in _dish.swaps), _dish.id

# A box must keep a staple and a day must keep protein, or a person writes the plan.
STAPLES = frozenset(
    "ganji thin_daliya khichdi_thin kanji_moong ragi_malt ragi_milk curd_rice curd_daliya upma idli idli_plain daliya ghee_daliya "
    "khichdi methi_khichdi veg_khichdi millet_khichdi soft_rice mashed_rice ginger_rice oats oats_water phulka jowar ragi_mudde".split()
)
PROTEIN_TAGS = frozenset({"lentil", "dairy", "soy", "nuts"})

BY_NAME = {d.name: d for d in DISHES.values()}
assert len(BY_NAME) == len(DISHES)

# What a dish is for. A family may only change a dish for another of the same kind.
_KINDS = {
    "soup": "moong_broth moong_soup veg_soup lauki_soup pumpkin_soup drumstick_soup",
    "drink": "jeera_water ajwain_water barley_water coconut_water buttermilk turmeric_milk badam_milk",
    "fruit": "apple pear banana papaya guava orange",
    "bite": "dates til_laddu badam",
    "protein": "curd thick_dal paneer_mash tofu_mash palak_dal sprouts paneer_bhurji tofu_bhurji",
    "vegetable": "potato pumpkin lauki ridge beans_palya beet_carrot",
}
CATEGORY: dict[str, str] = {i: kind for kind, ids in _KINDS.items() for i in ids.split()} | {i: "staple" for i in STAPLES}
assert CATEGORY.keys() == DISHES.keys()

CONTAINS = {"dairy": "milk", "gluten": "wheat or gluten", "nuts": "nuts", "soy": "soy", "sesame": "sesame"}


def contains(name: str) -> list[str] | None:
    """Allergens to show beside a dish. None for a dish written by hand, where we do not know."""
    dish = BY_NAME.get(name)
    return [label for tag, label in CONTAINS.items() if tag in dish.tags] if dish else None

# ------------------------------------------------------------------ allergies, as families write them
ALLERGENS: dict[str, str] = {
    "dairy": r"milk|dairy|curd|yogh?urt|lactose|paneer|ghee|butter\w*|cheese|majjige|dahi|doodh",
    "gluten": r"wheat|gluten|gehu|atta|maida|suji|sooji|rava|barley|oats?|c(?:o)?eliac",
    "nuts": r"nuts?|almonds?|badam|cashews?|kaju|peanuts?|groundnuts?|walnuts?|pista\w*",
    "soy": r"soya?|tofu",
    "sesame": r"sesame|til",
    "lentil": r"dals?|daal|lentils?|moong|mung|urad|legumes?|pulses?",
    "rice": r"rice|chawal|akki",
    "fruit": r"fruits?|bananas?|apples?|papayas?|guavas?|oranges?|pears?",
}


def allergen_tags(text: str) -> set[str]:
    """Tags to forbid. Cautious by design: 'no milk allergy' still removes milk."""
    return {tag for tag, words in ALLERGENS.items() if re.search(rf"\b(?:{words})\b", text, re.IGNORECASE)}


NO_ALLERGY = re.compile(r"\s*(?:none|no|nil|na|n/a|no allerg(?:y|ies)|nothing|-)?\s*\.?\s*", re.IGNORECASE)


def understood_allergies(text: str) -> bool:
    """False when the family wrote something the kitchen rules cannot act on."""
    if NO_ALLERGY.fullmatch(text):
        return True
    parts = [p for p in re.split(r",|;|/|&|\band\b", text) if p.strip()]
    return all(allergen_tags(p) for p in parts)
