"""Leaving out side items, paid extras, and a different address for one day."""
import itertools
import random

import pytest

import choices
import extras as extra_rules
import settings
from database import Choice
from dishes import BY_NAME, CATEGORY, PROTEIN_TAGS, STAPLES, allergen_tags
from protocols import PROTOCOLS
from test_api import auth, clean, client, reads  # noqa: F401
from test_fulfilment import Flow, at, d, fresh  # noqa: F401
from test_menu_privacy import patient

PRICES = {"caregiver_meal": 90, "coconut_water": 40, "fruit_bowl": 50, "extra_soup": 45}


@pytest.fixture
def priced(monkeypatch):
    monkeypatch.setattr(settings, "EXTRA_PRICES", dict(PRICES))


# ---- leaving out side items, for every condition
@pytest.mark.parametrize("code", sorted(PROTOCOLS))
def test_only_side_items_can_be_left_out_and_never_the_days_protein(code):
    rng = random.Random(code)
    for com, drugs, allergy in itertools.product([(), ("diabetes",)], [(), ("Warf 5",)], ["", "milk"]):
        made = patient(code, com, drugs, allergy)
        if made is None:
            continue
        order, protocol = made
        picked: list[Choice] = []
        for _ in range(30):
            day, box = rng.randint(1, 7), rng.choice(choices.BOXES)
            k = rng.randrange(len(order.approved_plan[day - 1][box]))
            plan = choices.chosen_plan(order, picked, gaps=True)
            if not choices.removable(order, protocol, plan, day, box, k):
                continue
            assert CATEGORY[BY_NAME[order.approved_plan[day - 1][box][k]].id] in choices.REMOVABLE
            picked = [c for c in picked if (c.day, c.box, c.position) != (day, box, k)]
            picked.append(Choice(day=day, box=box, position=k, chosen="", by="family"))
            cooked = choices.chosen_plan(order, picked)
            for n, (now, base) in enumerate(zip(cooked, order.approved_plan), start=1):
                for b in choices.BOXES:
                    assert any(BY_NAME[x].id in STAPLES for x in now[b]) == any(BY_NAME[x].id in STAPLES for x in base[b])
                    assert now[b], (code, n, b)
                if any(BY_NAME[x].tags & PROTEIN_TAGS for x in base["morning"] + base["evening"]):
                    assert any(BY_NAME[x].tags & PROTEIN_TAGS for x in now["morning"] + now["evening"]), (code, n)
                changes = sum(1 for b in choices.BOXES for x in choices.chosen_plan(order, picked, gaps=True)[n - 1][b]
                              if x not in base[b] or x == "")
                assert changes <= choices.MAX_CHANGES_A_DAY


def find(x, test):
    for r in x["menu"]:
        for b in choices.BOXES:
            for k, dish in enumerate(r[b]):
                if test(dish):
                    return r["day"], b, k, dish
    raise AssertionError("not found")


def test_leave_out_and_bring_back_on_the_order_page(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    day, box, k, dish = find(f.fam().json(), lambda dish: dish["removable"])
    x = f.fam("choose", dict(day=day, box=box, position=k, dish="")).json()
    row = next(r for r in x["menu"] if r["day"] == day)[box][k]
    assert row["removed"] and row["restorable"] and row["name"] == dish["name"]
    label = f.c.get(f"/api/v1/kitchen/prep-sheet?date={d(day)}", headers=auth).json()["labels"][0]
    assert dish["name"] not in label[box] and label[box]
    assert any(c["chosen"] == "Left out" for c in f.order()["choices"])
    assert f.fam("choose", dict(day=day, box=box, position=k, dish="Thin ganji (rice water)")).status_code == 409  # bring it back first
    f.fam("choose", dict(day=day, box=box, position=k, dish=dish["name"]))
    assert dish["name"] in f.c.get(f"/api/v1/kitchen/prep-sheet?date={d(day)}", headers=auth).json()["labels"][0][box]


def test_a_main_dish_cannot_be_left_out(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    day, box, k, dish = find(f.fam().json(), lambda dish: BY_NAME[dish["name"]].id in STAPLES)
    assert not dish["removable"]
    assert f.fam("choose", dict(day=day, box=box, position=k, dish="")).status_code == 409


# ---- extras
def test_no_price_no_extra(client, reads, auth, at, monkeypatch):  # noqa: F811
    monkeypatch.setattr(settings, "EXTRA_PRICES", {})  # whatever prices the real .env sets
    x = Flow(client, auth).approve().pay().fam().json()
    assert all(r["extra_offers"] == [] for r in x["menu"])


def test_extras_are_offered_added_cooked_and_collected(client, reads, auth, at, priced):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    day1 = f.fam().json()["menu"][0]
    kinds = {o["kind"] for o in day1["extra_offers"]}
    assert "caregiver_meal" in kinds
    f.fam("extra", dict(day=1, box="evening", kind="caregiver_meal", add=True))
    soup = next((o for o in day1["extra_offers"] if o["kind"] == "extra_soup"), None)
    if soup:
        f.fam("extra", dict(day=1, box="morning", kind="extra_soup", add=True))
    x = f.fam().json()
    assert {e["kind"] for e in x["menu"][0]["extras"]} == {"caregiver_meal"} | ({"extra_soup"} if soup else set())
    assert f.fam("extra", dict(day=1, box="evening", kind="caregiver_meal", add=True)).status_code == 409  # only one
    label = f.c.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=auth).json()["labels"][0]
    assert any(n.startswith("Extra: Caregiver meal") for n in label["evening"])
    at(1, 9)
    stop = f.c.get("/api/v1/deliveries", headers=auth).json()["stops"][0]
    assert stop["collect"] == 90 + (45 if soup else 0) and any("Caregiver" in e for e in stop["extras"])
    assert f.order()["extras"]
    at(0, 10)
    f.fam("extra", dict(day=1, box="evening", kind="caregiver_meal", add=False))
    assert not any(e["kind"] == "caregiver_meal" for e in f.fam().json()["menu"][0]["extras"])


def test_extras_close_at_8pm(client, reads, auth, at, priced):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    at(0, 20)
    assert f.fam().json()["menu"][0]["extra_offers"] == []
    assert f.fam("extra", dict(day=1, box="evening", kind="caregiver_meal", add=True)).status_code == 409


@pytest.mark.parametrize("change,blocked", [
    (dict(medications=[__import__("conftest").med("Aldactone 25", "potassium_sparing")]), "coconut_water"),
    (dict(comorbidities=["diabetes"]), None),
])
def test_patient_extras_follow_the_patients_rules(client, reads, auth, at, priced, change, blocked):  # noqa: F811
    reads(**change)
    f = Flow(client, auth, data={"allergies": "papaya"}).approve().pay()
    x = f.fam().json()
    banned = set()
    for r in x["menu"]:
        kinds = {o["kind"] for o in r["extra_offers"]}
        if blocked:
            assert blocked not in kinds
        for o in r["extra_offers"]:
            if o["kind"] in ("fruit_bowl", "extra_soup"):
                name = o["label"].split(": ", 1)[1]
                tags = BY_NAME[name].tags
                assert "papaya" not in name.lower()
                if change.get("comorbidities"):
                    assert not tags & {"high_gi", "sweet"}, name
                banned |= tags & allergen_tags("papaya")
    assert not banned


def test_every_patient_extra_passes_every_rule_for_every_condition(priced):
    for code in sorted(PROTOCOLS):
        for com, drugs, allergy in itertools.product([(), ("diabetes",)], [(), ("Aldactone",), ("Warf 5",)], ["", "milk", "fruit"]):
            made = patient(code, com, drugs, allergy)
            if made is None:
                continue
            order, protocol = made
            from database import OrderOptions
            opts = OrderOptions(order_id="x", protocol_code=code, swaps_allowed=True, by="t")
            plan = choices.chosen_plan(order, [])
            banned = choices.forbidden(order, protocol) | allergen_tags(allergy)
            for day in range(1, 8):
                stage = next(s for s in protocol.stages if s.code == plan[day - 1]["stage"])
                for kind in extra_rules.KINDS.values():
                    if not kind.for_patient:
                        continue
                    item = extra_rules.patient_item(order, opts, plan, day, kind)
                    if item:
                        dish = BY_NAME[item]
                        assert not dish.tags & banned and dish.texture <= stage.texture, (code, day, item)
                        assert dish.id in kind.candidates


def test_dietitian_fixed_menu_allows_only_the_caregiver_meal(client, reads, auth, at, priced):  # noqa: F811
    f = Flow(client, auth).approve(allow_swaps=False).pay()
    offers = {o["kind"] for o in f.fam().json()["menu"][0]["extra_offers"]}
    assert offers == {"caregiver_meal"}
    assert f.fam("extra", dict(day=1, box="morning", kind="extra_soup", add=True)).status_code == 409


def test_extras_before_payment_and_after_cancelling(client, reads, auth, at, priced):  # noqa: F811
    f = Flow(client, auth).approve()
    assert f.fam("extra", dict(day=2, box="evening", kind="caregiver_meal", add=True)).status_code == 200
    f.fam("cancel")
    assert f.fam("extra", dict(day=3, box="evening", kind="caregiver_meal", add=True)).status_code == 409


# ---- a different address for one day
def test_one_day_at_a_different_address(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    assert f.fam("address", dict(date=d(2), address="Ward 4, City Hospital, Sampleville")).status_code == 200
    assert next(r for r in f.fam().json()["menu"] if r["day"] == 2)["address"] == "Ward 4, City Hospital, Sampleville"
    at(2, 9)
    stop = f.c.get("/api/v1/deliveries", headers=auth).json()["stops"][0]
    assert stop["address"].startswith("Ward 4") and stop["address_changed"]
    at(3, 9)
    stop = f.c.get("/api/v1/deliveries", headers=auth).json()["stops"][0]
    assert not stop["address_changed"]


@pytest.mark.parametrize("body,code", [
    (dict(date=d(9), address="Ward 4, City Hospital"), 409), (dict(date=d(2), address="short"), 422), (dict(date=d(0), address="Ward 4, City Hospital"), 409),
])
def test_day_address_rules(client, reads, auth, at, body, code):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    assert f.fam("address", body).status_code == code


def test_a_locked_day_keeps_its_address(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth).approve().pay()
    f.fam("address", dict(date=d(2), address="Ward 4, City Hospital"))
    at(1, 20)
    assert f.fam("address", dict(date=d(2), address=None)).status_code == 409
