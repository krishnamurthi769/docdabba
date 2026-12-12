"""Orders typed in from WhatsApp, and the taste box."""
import datetime as dt

import pytest

import privacy
import settings
import taste
from database import Order, SessionLocal, TasteOrder
from dishes import BY_NAME, CONTAINS
from test_api import auth, clean, client  # noqa: F401
from test_fulfilment import T0, at, d, fresh  # noqa: F401

BASE = dict(
    patient_name="Test Patient", phone="98765 43210", address="12 Test Road, Sampleville", allergies="", consent_note="WhatsApp, 1 Dec",
    consent_confirmed=True, condition="typhoid", diagnosis_as_written="Enteric fever", age_band="adult", fever_status="recovering",
    medicines=["Cifran 500", "Dolo 650"], comorbidities=[], doctor_diet_notes="Soft diet", referred_by="Dr Rao, City Clinic",
)


def manual(client, auth, **change):  # noqa: F811
    return client.post("/api/v1/orders/manual", json={**BASE, **change}, headers=auth)


# ---- typed-in orders
def test_a_typed_in_order_follows_the_same_rules(client, auth, at):  # noqa: F811
    r = manual(client, auth, comorbidities=["diabetes"])
    assert r.status_code == 201, r.text
    o = r.json()
    assert o["status"] == "PENDING_DIETITIAN_APPROVAL" and o["plan_code"] == "typhoid" and len(o["draft"]["plan"]) == 7
    assert "paneer" in o["draft"]["forbidden_tags"] and "high_gi" in o["draft"]["forbidden_tags"]  # Cifran and diabetes
    assert [m["drug_class_guess"] for m in o["extraction"]["medications"]] == ["fluoroquinolone", "antipyretic"]
    assert o["referred_by"] == "Dr Rao, City Clinic" and o["phone"] == "+919876543210"
    assert "Given on WhatsApp (WhatsApp, 1 Dec); recorded by Test Dietitian." in o_consent(o["id"])
    assert any("not stored" in n for n in o["extraction"]["uncertainty_notes"])
    # and the family can follow it like any other order
    assert client.post("/api/v1/track", json={"reference": o["reference"], "phone": "9876543210"}).json()["order"]["state"] == "REVIEW"


def o_consent(order_id):
    with SessionLocal() as db:
        return db.get(Order, order_id).consent_text


@pytest.mark.parametrize("change,blocked", [
    (dict(condition="kidney_disease"), True), (dict(age_band="child"), True), (dict(comorbidities=["pregnancy"]), True), (dict(condition="other"), True),
    (dict(condition="unknown"), True), (dict(doctor_diet_notes="Nil by mouth"), True), (dict(allergies="something unusual"), True),
    (dict(condition="dengue"), "suggestion"), (dict(allergies="milk"), False), (dict(allergies="None"), False),
])
def test_typed_in_orders_hit_the_same_safety_gates(client, auth, change, blocked):  # noqa: F811
    o = manual(client, auth, **change).json()
    if blocked is True:
        assert o["status"] == "MANUAL_REVIEW_REQUIRED" and o["draft"]["plan"] == []
    elif blocked == "suggestion":
        assert o["status"] == "MANUAL_REVIEW_REQUIRED" and len(o["draft"]["plan"]) == 7
    else:
        assert o["status"] == "PENDING_DIETITIAN_APPROVAL"
        if change.get("allergies") == "milk":
            assert "dairy" in o["draft"]["forbidden_tags"]


@pytest.mark.parametrize("bad", [
    dict(consent_confirmed=False), dict(consent_confirmed=None), dict(consent_note=""), dict(phone="12345"), dict(address="x"),
    dict(diagnosis_as_written=""), dict(condition="flu"), dict(medicines=["x" * 81]), dict(comorbidities=["gout"]), dict(age_band="teen"),
])
def test_typed_in_orders_need_consent_and_good_details(client, auth, bad):  # noqa: F811
    assert manual(client, auth, **bad).status_code == 422
    with SessionLocal() as db:
        assert db.query(Order).count() == 0


def test_only_staff_can_type_in_orders(client):  # noqa: F811
    assert client.post("/api/v1/orders/manual", json=BASE).status_code == 401


def test_typed_in_orders_can_be_approved_paid_and_cooked(client, auth, at):  # noqa: F811
    o = manual(client, auth).json()
    assert client.patch(f"/api/v1/orders/{o['id']}/approve", json={}, headers=auth).status_code == 200
    assert client.post(f"/api/v1/orders/{o['id']}/payment", json={"action": "confirm"}, headers=auth).status_code == 200
    assert client.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=auth).json()["patients"] == 1


# ---- taste box
def book(client, **change):  # noqa: F811
    body = dict(name="Asha Test", phone="98765 43210", address="12 Test Road, Sampleville", allergies="", date=d(1), slot="evening", consent=True)
    return client.post("/api/v1/taste", json={**body, **change})


def test_the_taste_box_is_mild_and_free_of_common_allergens():
    for name in taste.MENU:
        tags = BY_NAME[name].tags
        assert not tags & set(CONTAINS) and BY_NAME[name].texture <= 1, name
    assert taste.clashes("milk, wheat, nuts, soy, sesame") == []
    assert taste.clashes("moong dal") and taste.clashes("papaya")


def test_info_and_booking(client, at, monkeypatch):  # noqa: F811
    monkeypatch.setattr(settings, "TASTE_BOX_PRICE", 120)
    info = client.get("/api/v1/taste").json()
    assert [m["name"] for m in info["menu"]] == list(taste.MENU) and info["price"] == 120 and info["dates"][0] == d(1) and len(info["dates"]) == 14
    r = book(client)
    assert r.status_code == 201 and r.json()["reference"].startswith("TB-") and r.json()["price"] == 120


@pytest.mark.parametrize("hour,day,ok", [(10, 1, True), (19, 1, True), (20, 1, False), (20, 2, True), (10, 0, False), (10, 14, True), (10, 15, False)])
def test_taste_dates_follow_the_8pm_lock(client, at, hour, day, ok):  # noqa: F811
    at(0, hour)
    assert book(client, date=d(day)).status_code == (201 if ok else 409)


@pytest.mark.parametrize("bad", [dict(consent=False), dict(phone="123"), dict(slot="lunch"), dict(address="x"), dict(name="")])
def test_bad_taste_requests(client, at, bad):  # noqa: F811
    assert book(client, **bad).status_code == 422


def test_an_allergy_to_the_box_is_refused_kindly(client, at):  # noqa: F811
    r = book(client, allergies="moong")
    assert r.status_code == 409 and "message us" in r.json()["detail"]
    assert book(client, allergies="peanuts").status_code == 201  # nothing in the box has nuts


def test_one_taste_box_per_number_a_month(client, at):  # noqa: F811
    assert book(client).status_code == 201
    assert book(client, phone="+91 98765 43210", date=d(3)).status_code == 409
    assert book(client, phone="9876500000").status_code == 201


def test_nothing_is_cooked_until_staff_confirm_and_then_it_is(client, auth, at):  # noqa: F811
    t = book(client, allergies="peanuts").json()
    sheet = lambda: client.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=auth).json()  # noqa: E731
    assert sheet()["taste_boxes"] == 0
    row = client.get("/api/v1/taste/orders", headers=auth).json()[0]
    assert row["state"] == "NEW" and row["allergies"] == "peanuts"
    url = f"/api/v1/taste/orders/{row['id']}"
    assert client.post(url, json={"action": "deliver"}, headers=auth).status_code == 409  # not confirmed yet
    assert client.post(url, json={"action": "confirm"}, headers=auth).json()["state"] == "CONFIRMED"
    s = sheet()
    assert s["taste_boxes"] == 1 and s["patients"] == 0
    label = s["labels"][0]
    assert label["reference"] == t["reference"] and label["evening"] == list(taste.MENU) and label["allergies"] == "peanuts"
    assert {r["dish"]: r["portions"] for r in s["evening"]}["Soft moong dal khichdi"] == 1
    assert client.post(url, json={"action": "deliver"}, headers=auth).status_code == 409  # not its day yet
    at(1, 19)
    assert [x["reference"] for x in client.get(f"/api/v1/deliveries?date={d(1)}", headers=auth).json()["taste"]] == [t["reference"]]
    assert client.post(url, json={"action": "miss"}, headers=auth).status_code == 409  # needs a reason
    assert client.post(url, json={"action": "miss", "note": "No one home"}, headers=auth).json()["note"] == "No one home"
    assert client.post(url, json={"action": "reopen"}, headers=auth).json()["state"] == "CONFIRMED"
    assert client.post(url, json={"action": "deliver"}, headers=auth).json()["state"] == "DELIVERED"
    assert client.post(url, json={"action": "cancel", "note": "x"}, headers=auth).status_code == 409


def test_cancelled_boxes_are_not_cooked(client, auth, at):  # noqa: F811
    book(client)
    row = client.get("/api/v1/taste/orders", headers=auth).json()[0]
    assert client.post(f"/api/v1/taste/orders/{row['id']}", json={"action": "cancel"}, headers=auth).status_code == 409
    client.post(f"/api/v1/taste/orders/{row['id']}", json={"action": "cancel", "note": "Changed mind"}, headers=auth)
    assert client.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=auth).json()["taste_boxes"] == 0


def test_taste_staff_endpoints_are_locked(client):  # noqa: F811
    assert client.get("/api/v1/taste/orders").status_code == 401
    assert client.post("/api/v1/taste/orders/1", json={"action": "confirm"}).status_code == 401


def test_taste_boxes_are_deleted_after_the_set_days(client, at):  # noqa: F811
    book(client)
    with SessionLocal() as db:
        privacy.apply_retention(db)
        assert db.query(TasteOrder).count() == 1
        db.query(TasteOrder).update({"date": T0.date() - dt.timedelta(days=settings.RETENTION_DAYS + 1)})
        db.commit()
        privacy.apply_retention(db)
        assert db.query(TasteOrder).count() == 0


def test_taste_form_is_rate_limited(client, at):  # noqa: F811
    codes = [book(client, phone=f"98765000{n:02d}").status_code for n in range(11)]
    assert codes == [201] * 10 + [429]
    assert client.post("/api/v1/cooking-help", json=dict(name="Asha Test", phone="9876543210", dishes=["khichdi"], how="call", consent=True)).status_code == 201  # its own limit


# ---- following a taste box on Track order
def follow(client, ref, phone="9876543210"):  # noqa: F811
    return client.post("/api/v1/track", json={"reference": ref, "phone": phone})


def test_track_order_finds_a_taste_box(client, auth, at):  # noqa: F811
    ref = book(client).json()["reference"]
    for typed in (ref, ref.lower(), ref.replace("-", " "), ref.replace("-", "")):
        r = follow(client, typed)
        assert r.status_code == 200, (typed, r.text)
        x = r.json()
        assert x["token"] is None and x["order"] is None and x["taste"]["reference"] == ref
    t = x["taste"]
    assert t["state"] == "NEW" and t["first_name"] == "Asha" and t["can_cancel"] and [m["name"] for m in t["menu"]] == list(taste.MENU)
    assert "phone" not in t and "address" not in t


def test_a_wrong_phone_finds_no_taste_box_and_counts_as_a_guess(client, at):  # noqa: F811
    ref = book(client).json()["reference"]
    assert follow(client, ref, "9876543211").status_code == 404
    assert follow(client, "TB-ZZZZZZ").status_code == 404
    for n in range(10):
        follow(client, ref, f"98765432{n:02d}")
    assert follow(client, ref).status_code == 429


def test_family_can_cancel_a_taste_box_until_8pm_before(client, auth, at):  # noqa: F811
    ref = book(client).json()["reference"]
    cancel = lambda **k: client.post("/api/v1/taste/cancel", json={"reference": ref, "phone": "9876543210", **k})  # noqa: E731
    assert client.post("/api/v1/taste/cancel", json={"reference": ref, "phone": "9876543211"}).status_code == 404
    at(0, 20)
    assert cancel().status_code == 409  # tomorrow's cooking is fixed
    at(0, 10)
    r = cancel(reason="Not needed").json()
    assert r["state"] == "CANCELLED" and not r["can_cancel"]
    row = client.get("/api/v1/taste/orders", headers=auth).json()[0]
    assert row["by"] == "family" and "Not needed" in row["note"]
    assert cancel().status_code == 409


def test_plan_references_still_work_and_bad_ones_say_both_kinds(client, at):  # noqa: F811
    r = client.post("/api/v1/track", json={"reference": "XX-1", "phone": "9876543210"})
    assert r.status_code == 422 and "TB-" in r.text and "DD-" in r.text
    assert follow(client, "DD-ZZZZZZ").status_code == 404
    assert client.post("/api/v1/taste/cancel", json={"reference": "DD-ABCDEF", "phone": "9876543210"}).status_code == 422
