import itertools
import json
import typing

import pytest

import drugs
import rule_engine as rules
from conftest import make_extraction, med
from dishes import ALLERGENS, BY_NAME, DISHES, PROTEIN_TAGS, STAPLES, allergen_tags, understood_allergies
from protocols import PACKAGES, PERSONAL, PROTOCOLS
from schemas import Comorbidity, Condition, DayPlan, DrugClass, PlanCode, PrescriptionExtraction

BLOCK = "MANUAL_REVIEW_REQUIRED"
OK = "PENDING_DIETITIAN_APPROVAL"
ALL = set(PROTOCOLS)


def draft_for(allergies="", plan="auto", signed=ALL, **changes):
    return rules.build_diet_draft(make_extraction(**changes), plan, allergies, signed)


def dishes(draft):
    return [d for day in draft.plan for d in day.morning + day.evening]


def tags(draft):
    return set().union(*(BY_NAME[d].tags for d in dishes(draft)), set())


# ---- the catalogue
def test_every_condition_is_handled_exactly_one_way():
    for cond in typing.get_args(Condition):
        assert (cond in PROTOCOLS) + (cond in PERSONAL) + (cond in ("other", "unknown")) == 1, cond
    assert len(PROTOCOLS) == 20
    assert {p.package for p in PROTOCOLS.values()} | {"personal"} == set(PACKAGES)
    assert set(PACKAGES) | {"auto"} == set(typing.get_args(PlanCode))
    assert set(drugs.DRUG_NAMES) | set(drugs.WHOLE_WORDS) | set(drugs.RISKY) <= set(typing.get_args(DrugClass))
    assert set(rules.PERSONAL_COMORBIDITIES) <= set(typing.get_args(Comorbidity))


@pytest.mark.parametrize("p", PROTOCOLS.values(), ids=lambda p: p.code)
def test_written_menus_obey_their_own_protocol(p):
    banned = p.forbid | ({"high_gi", "sweet"} if p.diabetic else set())
    for s in p.stages:
        assert s.menus
        for box in itertools.chain(*s.menus):
            assert 2 <= len(box) == len(set(box)) and STAPLES & set(box), box
            for i in box:
                assert not DISHES[i].tags & banned, i
                assert DISHES[i].texture <= s.texture, i
    for start in p.calendar:
        plan = rules.build_plan(p, start)
        assert len(plan) == 7 and rules.red_list_violations(plan, p) == []
    assert p.avoid and p.danger and p.summary


def test_only_the_playbook_protocol_is_pre_approved():
    assert [p.code for p in PROTOCOLS.values() if p.pre_approved] == ["typhoid"]


# ---- gates
@pytest.mark.parametrize(
    "changes",
    [
        dict(legibility_score=0.7499), dict(legibility_score=0.0), dict(legibility_score=float("nan")),
        dict(legibility_score=85.0), dict(legibility_score=-1.0), dict(document_type="unreadable"), dict(age_band="child"),
        *[dict(primary_condition=c) for c in (*PERSONAL, "other", "unknown") if c != "child"],
        *[dict(comorbidities=[c]) for c in rules.PERSONAL_COMORBIDITIES],
        dict(comorbidities=["none", "kidney_disease"]),
        *[dict(doctor_diet_notes=n) for n in (
            "NPO till tomorrow", "Nil by mouth", "Clear liquids for 2 days", "Liquid diet", "Fluid restriction 1 L/day", "Restrict salt",
            "Low protein diet", "renal diet", "RT feeds 2 hrly", "salt-free diet", "N.P.O")],
    ],
)
def test_gate_blocks_and_gives_no_plan(changes):
    draft = draft_for(**changes)
    assert draft.status == BLOCK and draft.plan == [] and draft.starting_stage is None and draft.manual_review_reasons


@pytest.mark.parametrize("note", ["Soft bland diet, plenty of oral fluids", "High protein diet", "Light food", "Avoid spicy", None])
def test_ordinary_advice_does_not_block(note):
    assert draft_for(doctor_diet_notes=note).status == OK


def test_legibility_boundary_is_inclusive():
    assert draft_for(legibility_score=0.75).status == OK


@pytest.mark.parametrize("plan,ok", [("auto", True), ("typhoid", True), ("maternity", False), ("long_term", False), ("personal", False)])
def test_chosen_package_must_match_the_document(plan, ok):
    assert (draft_for(plan=plan).status == OK) == ok


@pytest.mark.parametrize("code", [c for c in PROTOCOLS if c != "typhoid"])
def test_unsigned_protocol_only_suggests(code):
    draft = draft_for(primary_condition=code, signed=())
    assert draft.status == BLOCK and len(draft.plan) == 7
    assert "not been signed off" in draft.manual_review_reasons[-1]
    assert draft_for(primary_condition=code).status == OK


def test_typhoid_needs_no_sign_off():
    assert draft_for(signed=()).status == OK


# ---- stages
@pytest.mark.parametrize("fever,stage", [("active_high", "stage_1"), ("unknown", "stage_1"), ("recovering", "stage_2"), ("afebrile", "stage_2")])
def test_typhoid_stage(fever, stage):
    draft = draft_for(fever_status=fever)
    assert draft.starting_stage == stage == draft.plan[0].stage
    assert [d.day for d in draft.plan] == list(range(1, 8))


def test_stage_1_calendar():
    assert [d.stage[-1] for d in draft_for(fever_status="active_high").plan] == list("1122233")


@pytest.mark.parametrize("fever", ["active_high", "recovering", "afebrile", "unknown"])
def test_dengue_never_skips_stage_1_when_fever_drops(fever):
    assert draft_for(primary_condition="dengue", fever_status=fever).starting_stage == "stage_1"


# ---- diabetes
@pytest.mark.parametrize(
    "changes",
    [dict(comorbidities=["diabetes"]), dict(medications=[med("Glycomet 500", "antidiabetic")]),
     dict(medications=[med("Glycomet GP-1", "other")]), dict(medications=[med("Inj. Human Mixtard", "unknown")])],
)
@pytest.mark.parametrize("fever", ["active_high", "recovering"])
def test_diabetic_typhoid_plan(changes, fever):
    draft = draft_for(fever_status=fever, **changes)
    text = " | ".join(dishes(draft)).lower()
    for banned in ("banana", "potato", "ganji", "rice water", "curd rice", "mashed rice", "boiled rice"):
        assert banned not in text
    assert "moong broth" in text and "daliya" in text and ("paneer" in text or "tofu" in text)
    assert rules.DIABETIC_MODIFIER in draft.kitchen_modifiers


def test_non_diabetic_plan_is_untouched():
    text = " ".join(dishes(draft_for(fever_status="active_high")))
    assert "1 ripe banana" in text and "Soft mashed boiled potato" in text and "Thin ganji (rice water)" in text


# ---- medicines
EXACT = "Print on dabba sticker: Keep a 2-hour gap between curd/buttermilk/milk and your antibiotic tablet."


@pytest.mark.parametrize("name,cls", [("Cifran 500", "fluoroquinolone"), ("CIPLOX-500", "other"), ("Oflox OZ", "unknown"), ("Tab. Levofloxacin", "macrolide")])
def test_fluoroquinolone_alert_is_exact(name, cls):
    draft = draft_for(medications=[med(name, cls)])
    assert EXACT in draft.clinical_alerts and draft.sticker_alerts == [EXACT]


@pytest.mark.parametrize("name,cls", [("Azee 500", "macrolide"), ("Taxim-O 200", "cephalosporin"), ("Dolo 650", "antipyretic"), ("Amoxicillin", "other"), ("Pan 40", "other"), ("Amlodipine", "other")])
def test_other_drugs_do_not_trigger_stickers(name, cls):
    draft = draft_for(medications=[med(name, cls)])
    assert draft.sticker_alerts == [] and draft.forbidden_tags == []


def test_diabetic_on_fluoroquinolone_gets_tofu_not_paneer():
    d = dishes(draft_for(comorbidities=["diabetes"], medications=[med("Cifran", "fluoroquinolone")]))
    assert "Soft tofu mash" in d and "Soft paneer mash" not in d


@pytest.mark.parametrize(
    "name,tag",
    [("Acitrom 2", "vit_k"), ("Warf 5", "vit_k"), ("Aldactone 25", "high_k"), ("Lasilactone", "high_k"), ("Thyronorm 50", "soy"), ("Doxy-1", "paneer")],
)
def test_medicine_removes_food(name, tag):
    for code in PROTOCOLS:
        draft = draft_for(primary_condition=code, medications=[med(name)])
        assert draft.plan == [] or tag not in tags(draft), code


@pytest.mark.parametrize("name,word", [("Orofer XT", "iron"), ("Thyronorm 50", "empty stomach"), ("Osteofos 70", "bone"), ("Amaryl 1", "skip"), ("Doxt SL", "doxycycline")])
def test_medicine_stickers(name, word):
    assert any(word in s for s in draft_for(medications=[med(name)]).sticker_alerts)


def test_low_sodium():
    assert draft_for(comorbidities=["hypertension"]).kitchen_modifiers == ["LOW_SODIUM: Reduce rock salt by 50%."]


def test_alerts_survive_a_blocked_draft():
    draft = draft_for(comorbidities=["kidney_disease", "hypertension", "diabetes"], medications=[med("Ciplox", "fluoroquinolone")])
    assert draft.status == BLOCK and draft.sticker_alerts and len(draft.kitchen_modifiers) == 2


# ---- allergies
@pytest.mark.parametrize("text,tag", [("milk", "dairy"), ("Lactose intolerant", "dairy"), ("wheat", "gluten"), ("peanuts", "nuts"), ("soya", "soy"), ("til", "sesame"), ("moong dal", "lentil")])
def test_allergy_words(text, tag):
    assert tag in allergen_tags(text) and understood_allergies(text)


def test_unknown_allergy_goes_to_a_person():
    for text in ("mustard", "milk, mustard", "some injection"):
        assert not understood_allergies(text)
        draft = draft_for(allergies=text)
        assert draft.status == BLOCK and draft.plan == []


@pytest.mark.parametrize("text", ["", "None", "no allergies", "NIL", "-"])
def test_no_allergy(text):
    assert draft_for(allergies=text).status == OK


# ---- the whole space
CASES = [
    (code, fever, com, drug, allergy)
    for code in PROTOCOLS
    for fever in ("active_high", "recovering")
    for com in itertools.chain.from_iterable(itertools.combinations(("diabetes", "hypertension", "heart_disease", "thyroid"), n) for n in range(5))
    for drug in (None, "Cifran", "Acitrom", "Aldactone", "Thyronorm")
    for allergy in ("", *ALLERGENS)
]


def test_no_combination_ever_serves_a_forbidden_food():
    words = dict(dairy="milk", gluten="wheat", nuts="nuts", soy="soya", sesame="til", lentil="dal", rice="rice", fruit="fruit")
    planned = blocked = 0
    for code, fever, com, drug, allergy in CASES:
        kw = dict(primary_condition=code, fever_status=fever, comorbidities=list(com), medications=[med(drug)] if drug else [])
        a = draft_for(allergies=words.get(allergy, ""), **kw)
        if not a.plan:
            assert a.status == BLOCK and any("No safe replacement" in r for r in a.manual_review_reasons)
            blocked += 1
            continue
        planned += 1
        p, found = PROTOCOLS[code], tags(a)
        banned = set(p.forbid) | set(a.forbidden_tags)
        banned |= {allergy} if allergy else set()
        banned |= {"high_gi", "sweet"} if "diabetes" in com or p.diabetic else set()
        banned |= {"fat"} if "heart_disease" in com else set()
        banned |= {"soy"} if "thyroid" in com or drug == "Thyronorm" else set()
        banned |= {"vit_k"} if drug == "Acitrom" else set()
        banned |= {"high_k"} if drug == "Aldactone" else set()
        banned |= {"paneer"} if drug == "Cifran" else set()
        assert not found & banned, (code, com, drug, allergy, found & banned)
        stage_texture = {s.code: s.texture for s in p.stages}
        for day in a.plan:
            assert any(BY_NAME[d].tags & PROTEIN_TAGS for d in day.morning + day.evening)
            for box in (day.morning, day.evening):
                assert len(box) == len(set(box)) >= 2
                assert any(BY_NAME[d].id in STAPLES for d in box), (code, com, drug, allergy, box)
                assert all(BY_NAME[d].texture <= stage_texture[day.stage] for d in box)
        assert rules.red_list_violations(a.plan, p) == [], (code, com, drug, allergy)
    print(f"{planned} planned, {blocked} sent to a person")
    assert planned + blocked == len(CASES) == 20 * 2 * 16 * 5 * 9 and planned > blocked > 0


def test_a_replacement_is_never_harder_to_chew():
    box = rules._build_box(["mashed_rice", "veg_soup"], frozenset({"fat"}), 1)
    assert "daliya" in box
    for i in rules._build_box(["ganji", "apple"], frozenset({"high_gi", "fruit"}), 0):
        assert DISHES[i].texture == 0
    with pytest.raises(rules.CannotSubstitute):  # daliya would fit every rule except texture
        rules._build_box(["mashed_rice", "veg_soup"], frozenset({"fat"}), 0)


def test_a_box_never_becomes_only_soup():
    with pytest.raises(rules.CannotSubstitute):
        rules._build_box(["khichdi_thin", "apple"], frozenset({"rice", "lentil", "gluten", "high_fibre"}), 0)


def test_dal_allergy_without_other_protein_goes_to_a_person():
    draft = draft_for(allergies="dal, milk, soya")
    assert draft.status == BLOCK and draft.plan == []


def test_gates_hold_for_every_condition_and_repeat_exactly():
    for cond, doc, score, age, com in itertools.product(
        typing.get_args(Condition), ["prescription", "unreadable"], [0.0, 0.74, 0.75, 1.0], ["child", "adult", "unknown"],
        [None, *rules.PERSONAL_COMORBIDITIES],
    ):
        kw = dict(primary_condition=cond, document_type=doc, legibility_score=score, age_band=age, comorbidities=[com] if com else [])
        a = draft_for(**kw)
        assert a == draft_for(**kw)
        must_block = cond not in PROTOCOLS or doc == "unreadable" or score < 0.75 or age == "child" or com is not None
        assert (a.status == BLOCK) == must_block == (a.plan == [])


# ---- red list
@pytest.mark.parametrize(
    "code,dish",
    [("typhoid", d) for d in ("Jowar roti", "Onion salad", "Toor dal", "Green chilli upma", "Rajma", "Dal tadka", "Raw oats")]
    + [("dengue", "Beetroot soup"), ("jaundice", "Rice with ghee"), ("gastroenteritis", "Warm milk"), ("gastritis", "Lemon rice"),
       ("diabetes", "Boiled rice"), ("diabetes", "Jaggery laddu"), ("hypertension", "Mango pickle"), ("thyroid", "Tofu curry"), ("anaemia", "Milk tea")],
)
def test_red_list_catches(code, dish):
    assert rules.red_list_violations([DayPlan(day=1, stage="stage_1", morning=[dish], evening=["Thick moong dal"])], PROTOCOLS[code])


def test_buttermilk_is_not_milk_or_butter():
    plan = [DayPlan(day=1, stage="stage_1", morning=["Fresh thin buttermilk"], evening=["Fresh thin buttermilk"])]
    for code in ("gastroenteritis", "jaundice", "anaemia"):
        assert rules.red_list_violations(plan, PROTOCOLS[code]) == []


def test_extraction_schema_cannot_carry_a_diet():
    fields = json.dumps(PrescriptionExtraction.model_json_schema()["properties"]).lower()
    assert "meal" not in fields and "menu" not in fields and "dish" not in fields


def test_website_shows_exactly_what_the_kitchen_uses():
    from pathlib import Path

    from export_protocols import site_data

    path = Path(__file__).resolve().parents[2] / "frontend" / "lib" / "protocols.json"
    assert json.loads(path.read_text(encoding="utf-8")) == site_data(), "run: python export_protocols.py"
