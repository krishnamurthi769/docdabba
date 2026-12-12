"""Safe dish choices, deletion, retention, and requests for a copy."""
import dataclasses
import datetime as dt
import itertools
import json
import random

import pytest
from sqlalchemy import select

import choices
import main
import privacy
import rule_engine as rules
import settings
from conftest import make_extraction, med
from database import Base, Cancellation, Choice, DayAddress, Erasure, Extra, Order, SessionLocal, TastingBox, engine, utcnow
from dishes import BY_NAME, CATEGORY, CONTAINS, DISHES, PROTEIN_TAGS, STAPLES, allergen_tags, contains
from protocols import PROTOCOLS
from schemas import DayPlan
from test_api import auth, clean, client, reads  # noqa: F401
from test_fulfilment import PHONE, Flow, at, d, flow, fresh  # noqa: F401

ALL = set(PROTOCOLS)


# ---- every choice is safe
def patient(code, comorbidities=(), drugs=(), allergies="", fever="active_high"):
    x = make_extraction(primary_condition=code, comorbidities=list(comorbidities), medications=[med(n) for n in drugs], fever_status=fever)
    draft = rules.build_diet_draft(x, "auto", allergies, ALL)
    if not draft.plan:
        return None
    order = Order(draft=draft.model_dump(), extraction=x.model_dump(), approved_plan=[p.model_dump() for p in draft.plan], allergies=allergies)
    return order, PROTOCOLS[code]


def check(order, protocol, plan):
    banned = choices.forbidden(order, protocol) | allergen_tags(order.allergies)
    stages = {s.code: s for s in protocol.stages}
    days = [DayPlan(**p) for p in plan]
    for day, base in zip(plan, order.approved_plan):
        names = day["morning"] + day["evening"]
        assert all(len(day[b]) == len(set(day[b])) for b in choices.BOXES) or any(len(base[b]) != len(set(base[b])) for b in choices.BOXES)
        for box in choices.BOXES:
            assert len(day[box]) == len(base[box])
            for now, was in zip(day[box], base[box]):
                dish = BY_NAME[now]
                assert not dish.tags & banned, (now, banned)
                assert dish.texture <= stages[day["stage"]].texture
                assert CATEGORY[dish.id] == CATEGORY[BY_NAME[was].id]
            if any(BY_NAME[n].id in STAPLES for n in base[box]):
                assert any(BY_NAME[n].id in STAPLES for n in day[box])
        if any(BY_NAME[n].tags & PROTEIN_TAGS for n in base["morning"] + base["evening"]):
            assert any(BY_NAME[n].tags & PROTEIN_TAGS for n in names)
    assert rules.red_list_violations(days, protocol) == rules.red_list_violations([DayPlan(**p) for p in order.approved_plan], protocol)


@pytest.mark.parametrize("code", sorted(PROTOCOLS))
def test_any_run_of_choices_stays_safe(code):
    rng, offered = random.Random(code), 0
    for com, drugs, allergy, fever in itertools.product(
        [(), ("diabetes",), ("hypertension", "heart_disease"), ("thyroid",)], [(), ("Cifran",), ("Warf 5",), ("Aldactone",)], ["", "milk", "wheat, soy", "peanuts"],
        ["active_high", "afebrile"],
    ):
        made = patient(code, com, drugs, allergy, fever)
        if made is None:
            continue
        order, protocol = made
        picked: list[Choice] = []
        for _ in range(25):
            day, box = rng.randint(1, 7), rng.choice(choices.BOXES)
            position = rng.randrange(len(order.approved_plan[day - 1][box]))
            plan = choices.chosen_plan(order, picked)
            options = choices.options_for(order, protocol, plan, day, box, position)
            assert len(options) <= choices.MAX_OPTIONS + 1 and len(options) == len(set(options))
            if not options:
                continue
            offered += 1
            assert plan[day - 1][box][position] in options  # what they have now is always shown
            name = rng.choice(options)
            picked = [c for c in picked if (c.day, c.box, c.position) != (day, box, position)]
            if name != order.approved_plan[day - 1][box][position]:
                picked.append(Choice(day=day, box=box, position=position, chosen=name, by="family"))
            check(order, protocol, choices.chosen_plan(order, picked))
    assert offered > 0, "no choices at all for this condition"


def test_at_most_two_dishes_change_in_a_day():
    order, protocol = patient("diabetes")
    picked: list[Choice] = []
    for box in choices.BOXES:
        for k, was in enumerate(order.approved_plan[0][box]):
            for name in choices.options_for(order, protocol, choices.chosen_plan(order, picked), 1, box, k):
                if name != was:
                    picked.append(Choice(day=1, box=box, position=k, chosen=name, by="family"))
                    break
    assert len(picked) == choices.MAX_CHANGES_A_DAY
    again = picked[0]
    assert choices.options_for(order, protocol, choices.chosen_plan(order, picked), 1, again.box, again.position)  # can still be changed back


def test_a_replacement_that_is_too_hard_to_chew_is_never_offered(monkeypatch):
    order, protocol = patient("typhoid")
    was = BY_NAME["Thin, watery moong dal khichdi (jeera, rock salt)"]
    harder = dataclasses.replace(was, swaps=("phulka", "khichdi", *was.swaps))  # texture 2 and 1; stage 1 allows 0
    monkeypatch.setitem(choices.BY_NAME, was.name, harder)
    offered = choices.options_for(order, protocol, choices.chosen_plan(order, []), 1, "morning", 0)
    assert was.name in offered and all(BY_NAME[n].texture == 0 for n in offered)


def test_a_dish_written_by_a_dietitian_is_never_replaced():
    order, protocol = patient("typhoid")
    order.approved_plan[0]["morning"][0] = "Special soup by Dr Rao"
    assert choices.options_for(order, protocol, choices.chosen_plan(order, []), 1, "morning", 0) == []


def test_dish_kinds_and_allergen_labels():
    assert CATEGORY.keys() == DISHES.keys() and all(CATEGORY[i] == "staple" for i in STAPLES)
    for dish in DISHES.values():
        assert contains(dish.name) == [CONTAINS[t] for t in CONTAINS if t in dish.tags]
    assert contains("Something new") is None
    assert "milk" in contains("Fresh plain curd") and contains("Warm jeera water") == []


# ---- choosing on the order page
def first_choice(order, day=None):
    for row in order["menu"]:
        if day and row["day"] != day:
            continue
        for box in choices.BOXES:
            for k, dish in enumerate(row[box]):
                other = [o for o in dish["options"] if o != dish["name"]]
                if other:
                    return dict(day=row["day"], box=box, position=k, dish=other[0]), dish["name"]
    raise AssertionError("no choice offered")


def test_family_chooses_and_the_kitchen_cooks_it(flow):  # noqa: F811
    x = flow.approve().fam().json()
    assert x["can_choose"] and len(x["menu"]) == 7 and all(r["date"] is None for r in x["menu"])  # the menu is shown before paying
    pick, was = first_choice(x, day=1)
    x = flow.fam("choose", pick).json()
    assert x["menu"][0][pick["box"]][pick["position"]]["original"] == was
    flow.pay()
    label = flow.c.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=flow.auth).json()["labels"][0]
    assert pick["dish"] in label[pick["box"]] and was not in label[pick["box"]]
    row = flow.order()
    assert row["choices"][0] == dict(day=1, box=pick["box"], original=was, chosen=pick["dish"], by="family")
    assert was in row["approved_plan"][0][pick["box"]]  # the approval itself is untouched
    flow.fam("choose", {**pick, "dish": was})
    assert flow.order()["choices"] == []


@pytest.mark.parametrize("bad", [
    dict(dish="Biryani"), dict(dish="2 soft phulkas, no oil"), dict(position=7), dict(day=0), dict(day=8), dict(box="lunch"), dict(position=-1), dict(dish=""),
])
def test_anything_outside_the_safe_list_is_refused(flow, bad):  # noqa: F811
    pick, _ = first_choice(flow.approve().fam().json(), day=1)
    assert flow.fam("choose", {**pick, **bad}).status_code in (409, 422)
    assert flow.order()["choices"] == []


@pytest.mark.parametrize("day,hour,ok", [(0, 19, True), (0, 20, False), (1, 9, False)])
def test_choices_close_at_8pm(flow, at, day, hour, ok):  # noqa: F811
    pick, _ = first_choice(flow.approve().pay().fam().json(), day=1)
    at(day, hour)
    r = flow.fam("choose", pick)
    assert r.status_code == (200 if ok else 409)
    if not ok:
        row = next(m for m in flow.fam().json()["menu"] if m["day"] == 1)
        assert row["locked"] and not any(x["options"] for b in choices.BOXES for x in row[b])


def test_a_choice_moves_with_its_day_when_a_date_is_skipped(flow):  # noqa: F811
    pick, _ = first_choice(flow.approve().pay().fam().json(), day=2)
    flow.fam("choose", pick)
    flow.fam("skip", {"date": d(2)})
    label = flow.c.get(f"/api/v1/kitchen/prep-sheet?date={d(3)}", headers=flow.auth).json()["labels"][0]
    assert label["day"] == 2 and pick["dish"] in label[pick["box"]]


def test_locked_days_keep_what_was_cooked_when_staff_reset(flow, at):  # noqa: F811
    x = flow.approve().pay().fam().json()
    a, b = first_choice(x, day=1)[0], first_choice(x, day=4)[0]
    flow.fam("choose", a)
    flow.fam("choose", b)
    at(1, 9)
    left = flow.staff("choices", {"reset": True}).json()["choices"]
    assert [c["day"] for c in left] == [1]


def test_manual_review_orders_are_fixed_until_the_dietitian_opens_them(client, reads, auth, at):  # noqa: F811
    reads(primary_condition="dengue")
    f = Flow(client, auth).approve(dietitian_notes="ok")
    x = f.fam().json()
    assert not x["can_choose"] and not any(dish["options"] for r in x["menu"] for b in choices.BOXES for dish in r[b])
    assert f.fam("choose", dict(day=1, box="morning", position=0, dish="Thin ganji (rice water)")).status_code == 409
    f.staff("choices", {"allow": True})
    assert f.fam().json()["can_choose"]
    f.staff("choices", {"allow": False})
    assert not f.fam().json()["can_choose"]


def test_dietitian_can_fix_a_menu_at_approval(flow):  # noqa: F811
    assert not flow.approve(allow_swaps=False).fam().json()["can_choose"]


@pytest.mark.parametrize("stop", ["cancel", "review"])
def test_no_choices_when_there_is_nothing_to_choose(flow, stop):  # noqa: F811
    if stop == "cancel":
        flow.approve()
        flow.fam("cancel")
    x = flow.fam().json()
    assert not x["can_choose"] and x["menu"] == []
    assert flow.fam("choose", dict(day=1, box="morning", position=0, dish="x")).status_code == 409


def test_allergy_is_respected_in_every_choice(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth, data={"allergies": "milk"}).approve()
    for r in f.fam().json()["menu"]:
        for b in choices.BOXES:
            for dish in r[b]:
                for name in (dish["name"], *dish["options"]):
                    assert "milk" not in (contains(name) or [])


# ---- deleting
def rows_about(order_id):
    out = {}
    with SessionLocal() as db:
        for table in (Order, *privacy.OWNED):
            column = Order.id if table is Order else table.order_id
            out[table.__tablename__] = len(db.scalars(select(table).where(column == order_id)).all())
    return out


def fill(f, at):  # noqa: F811
    """An order with a row in every table."""
    f.approve()
    f.fam("payment", {"utr": "123456789012"})
    f.pay()
    f.fam("choose", first_choice(f.fam().json(), day=3)[0])
    f.fam("skip", {"date": d(5)})
    f.fam("request", {"kind": "copy"})
    at(1, 9)
    f.c.post("/api/v1/deliveries", json=dict(order_id=f.id, date=d(1), box="morning", state="DELIVERED", note=""), headers=f.auth)
    with SessionLocal() as db:  # a paid extra and a one-day address, as a family would add them
        db.add(Extra(order_id=f.id, day=6, box="evening", kind="caregiver_meal", item="Caregiver meal", price=90, by="family"))
        db.add(DayAddress(order_id=f.id, date=dt.date.fromisoformat(d(6)), address="Ward 4, City Hospital", by="family"))
        db.commit()
    return f


def test_erasing_removes_every_trace_but_the_money(flow, at):  # noqa: F811
    fill(flow, at)
    flow.fam("cancel", {"reason": "Moved house"})
    at(3, 9)
    flow.staff("refund", {"reference": "RF-77"})
    before = rows_about(flow.id)
    assert all(before.values()), before
    held = engine.connect()  # SQLite empties its log by itself only when the last connection closes
    assert flow.fam("erase", {"confirm": "DELETE"}).json() == {"erased": True}
    assert not any(rows_about(flow.id).values())
    with SessionLocal() as db:
        left = db.scalars(select(Erasure)).one()
        assert (left.reference, left.amount, left.utr, left.refund_ref, left.by) == (flow.ref, 1500, "BANK1", "RF-77", "family")
        names = {c.name for c in Erasure.__table__.columns}
        assert not names & {"patient_name", "phone", "address", "allergies", "extraction", "draft", "plan_code", "order_id"}
    # and not on disk either, while other connections stay open as they do on a running server
    path = engine.url.database
    raw = open(path, "rb").read()
    for f in (path + "-wal",):
        try:
            raw += open(f, "rb").read()
        except FileNotFoundError:
            pass
    held.close()
    for text in (b"Test Patient", b"9876543210", b"Station Road", b"Moved house", b"Ward 4, City Hospital"):
        assert text not in raw, text


def test_every_table_about_an_order_is_erased():
    linked = {t.name for t in Base.metadata.tables.values() if "order_id" in t.columns}
    assert linked == {t.__tablename__ for t in privacy.OWNED}


def test_signed_out_everywhere_after_erasing(flow):  # noqa: F811
    flow.fam("cancel")
    assert flow.fam("erase", {"confirm": "DELETE"}).status_code == 200
    assert flow.fam().status_code == 401
    assert flow.c.post("/api/v1/track", json={"reference": flow.ref, "phone": PHONE}).status_code == 404
    assert flow.order is not None and flow.c.get("/api/v1/orders", headers=flow.auth).json() == []


@pytest.mark.parametrize("body", [{}, {"confirm": "delete"}, {"confirm": "yes"}, {"confirm": True}])
def test_erasing_needs_the_exact_word(flow, body):  # noqa: F811
    assert flow.fam("erase", body).status_code == 422 and rows_about(flow.id)["orders"] == 1


def test_erasing_waits_for_food_and_money(flow, at):  # noqa: F811
    def blocked(word):
        r = flow.fam("erase", {"confirm": "DELETE"})
        assert r.status_code == 409 and word in r.json()["detail"], r.text
        assert flow.fam().json()["erase_blocked"] and rows_about(flow.id)["orders"] == 1
    flow.approve()
    flow.fam("payment", {"utr": "123456789012"})
    blocked("checking a payment")
    flow.pay()
    blocked("Cancel the order first")
    at(0, 21)
    flow.fam("cancel")
    blocked("refund")
    flow.staff("refund", {"reference": "RF-1"})
    blocked("locked day")
    at(2, 9)
    assert flow.fam().json()["erase_blocked"] is None
    assert flow.fam("erase", {"confirm": "DELETE"}).status_code == 200


def test_erasing_one_order_leaves_the_others(client, reads, auth, at):  # noqa: F811
    a, b = fill(Flow(client, auth), at), None
    at(0)
    b = fill(Flow(client, auth), at)
    at(1, 9)
    a.fam("cancel")
    at(4, 9)
    a.staff("refund", {"reference": "RF-1"})
    keep = rows_about(b.id)
    assert a.fam("erase", {"confirm": "DELETE"}).status_code == 200
    assert rows_about(b.id) == keep and b.fam().status_code == 200


def test_staff_erase_needs_a_reason_and_obeys_the_same_rules(flow):  # noqa: F811
    assert flow.staff("erase", {"confirm": "DELETE"}).status_code == 422
    flow.approve().pay()
    assert flow.staff("erase", {"confirm": "DELETE", "reason": "Family phoned"}).status_code == 409
    assert rows_about(flow.id)["orders"] == 1


def test_a_reference_is_never_reused_after_erasing(flow, monkeypatch):  # noqa: F811
    flow.fam("erase", {"confirm": "DELETE"})
    codes = iter(list(flow.ref[3:]) + list("ABCDEF"))
    monkeypatch.setattr(main.secrets, "choice", lambda _a: next(codes))
    with SessionLocal() as db:
        assert main.new_reference(db) == "DD-ABCDEF"


# ---- automatic deletion
def age(order_id, days):
    with SessionLocal() as db:
        o = db.get(Order, order_id)
        for name in ("created_at", "confirmed_at", "approved_at"):
            if getattr(o, name):
                setattr(o, name, getattr(o, name) - dt.timedelta(days=days))
        db.commit()


def run_retention():
    with SessionLocal() as db:
        return privacy.apply_retention(db)


def test_finished_orders_go_after_the_set_days_and_not_before(flow, at, monkeypatch):  # noqa: F811
    monkeypatch.setattr(settings, "RETENTION_DAYS", 90)
    flow.approve().pay()
    age(flow.id, 400)  # old row: only the end of the meals counts
    at(7 + 90)
    assert run_retention() == 0 and rows_about(flow.id)["orders"] == 1
    at(7 + 91)
    assert run_retention() == 1 and rows_about(flow.id)["orders"] == 0
    with SessionLocal() as db:
        assert db.scalars(select(Erasure)).one().by == "automatic"


@pytest.mark.parametrize("live", ["checking", "scheduled", "active", "refund"])
def test_retention_never_touches_live_work(flow, at, live):  # noqa: F811
    flow.approve(start_date=d(300)) if live == "scheduled" else flow.approve()
    if live == "checking":
        flow.fam("payment", {"utr": "123456789012"})
    else:
        flow.pay()
    if live == "refund":
        flow.fam("cancel")
    age(flow.id, 400)
    at(3, 9)
    assert run_retention() == 0 and rows_about(flow.id)["orders"] == 1


@pytest.mark.parametrize("stage", ["review", "unpaid", "cancelled"])
def test_abandoned_orders_go_too(client, reads, auth, stage):  # noqa: F811
    f = Flow(client, auth)
    if stage != "review":
        f.approve()
    if stage == "cancelled":
        f.fam("cancel")
        with SessionLocal() as db:
            db.query(Cancellation).update({"at": utcnow() - dt.timedelta(days=400)})
            db.commit()
    age(f.id, settings.RETENTION_DAYS - 1)
    if stage != "cancelled":
        assert run_retention() == 0
    age(f.id, 5)
    assert run_retention() == 1


def test_old_clinic_enquiries_go(client):  # noqa: F811
    client.post("/api/v1/tasting-box", json=dict(clinic_name="City Clinic", contact_name="Dr A", phone="9876543210", city="Yadgir"))
    run_retention()
    with SessionLocal() as db:
        assert db.query(TastingBox).count() == 1
        db.query(TastingBox).update({"created_at": utcnow() - dt.timedelta(days=settings.ENQUIRY_RETENTION_DAYS + 1)})
        db.commit()
    run_retention()
    with SessionLocal() as db:
        assert db.query(TastingBox).count() == 0


@pytest.mark.parametrize("typed,days", [("", 90), ("0", 30), ("7", 30), ("-5", 90), ("abc", 90), ("180", 180)])
def test_a_slip_in_the_setting_cannot_wipe_live_work(monkeypatch, typed, days):
    monkeypatch.setenv("RETENTION_DAYS", typed)
    assert settings._days("RETENTION_DAYS", 90) == days


def test_a_retention_error_never_stops_the_site(client, auth, monkeypatch):  # noqa: F811
    monkeypatch.setattr(main, "_last_retention", None)
    monkeypatch.setattr(privacy, "apply_retention", lambda _db: 1 / 0)
    assert client.get("/api/v1/orders", headers=auth).status_code == 200


# ---- copies and corrections
def test_copy_and_correction_requests_reach_staff(flow):  # noqa: F811
    assert flow.fam("request", {"kind": "correct"}).status_code == 422
    assert flow.fam("request", {"kind": "copy"}).json()["open_requests"] == ["copy"]
    assert flow.fam("request", {"kind": "copy"}).status_code == 409
    flow.fam("request", {"kind": "correct", "note": "My flat number is 14"})
    desk = flow.c.get("/api/v1/privacy", headers=flow.auth).json()
    assert [r["kind"] for r in desk["requests"]] == ["correct", "copy"] and desk["retention_days"] == 90
    url = f"/api/v1/privacy/{desk['requests'][0]['id']}/done"
    assert flow.c.post(url, headers=flow.auth).status_code == 200 and flow.c.post(url, headers=flow.auth).status_code == 404
    assert flow.fam().json()["open_requests"] == ["copy"]


def test_the_copy_holds_everything_and_only_staff_can_get_it(flow, at):  # noqa: F811
    fill(flow, at)
    data = flow.c.get(f"/api/v1/orders/{flow.id}/export", headers=flow.auth).json()
    assert data["name"] == "Test Patient" and data["read_from_document"]["primary_condition"] == "typhoid" and data["dish_choices"] and data["deliveries"]
    assert flow.c.get(f"/api/v1/orders/{flow.id}/export", headers=flow.family).status_code == 401
    for path in ("privacy", f"orders/{flow.id}/export"):
        assert flow.c.get(f"/api/v1/{path}").status_code == 401
    for path in (f"orders/{flow.id}/erase", f"orders/{flow.id}/choices", "privacy/1/done", "track/erase", "track/choose", "track/request"):
        assert flow.c.post(f"/api/v1/{path}", json={}).status_code == 401


def test_the_site_menu_has_allergens_for_every_dish():
    from export_protocols import site_data
    data = json.loads(json.dumps(site_data()))
    named = {n for p in data["protocols"] for s in p["stages"] for m in s["menus"] for n in m["morning"] + m["evening"]}
    assert named <= set(data["contains"])
