"""Payment, delivery days, skips, cancellation, refunds and the family's order page."""
import base64
import datetime as dt
import itertools
import json
import random
from urllib.parse import parse_qs, urlparse

import pytest

import dates
import fulfilment
import main
import settings
from database import Billing, Cancellation, Order, SessionLocal, Skip
from dates import IST, PLAN_DAYS
from test_api import FORM, auth, clean, client, confirmed, reads, scan  # noqa: F401

T0 = dt.datetime(2026, 12, 1, 10, 0, tzinfo=IST)
PHONE = FORM["phone"]


@pytest.fixture(autouse=True)
def fresh():
    main.track_failures.hits.clear()
    main.track_reference_failures.hits.clear()


@pytest.fixture
def at(monkeypatch):
    """Set the clock."""

    def set_(day=0, hour=10, minute=0):
        now = (T0 + dt.timedelta(days=day)).replace(hour=hour, minute=minute)
        monkeypatch.setattr(dates, "clock", lambda: now)
        return now.date()

    set_()
    return set_


def d(n):
    return (T0.date() + dt.timedelta(days=n)).isoformat()


class Flow:
    def __init__(self, client, auth, data=None):  # noqa: F811
        self.c, self.auth = client, auth
        self.s, _ = confirmed(client, data=data or {})
        self.id, self.ref = self.s["order_id"], self.s["reference"]
        self.family = None

    def staff(self, path, body, method="post"):
        return getattr(self.c, method)(f"/api/v1/orders/{self.id}/{path}", json=body, headers=self.auth)

    def approve(self, **body):
        r = self.staff("approve", body, "patch")
        assert r.status_code == 200, r.text
        return self

    def pay(self):
        r = self.staff("payment", {"action": "confirm", "reference": "BANK1"})
        assert r.status_code == 200, r.text
        return self

    def login(self):
        r = self.c.post("/api/v1/track", json={"reference": self.ref, "phone": PHONE})
        assert r.status_code == 200, r.text
        self.family = {"Authorization": f"Bearer {r.json()['token']}"}
        return r.json()["order"]

    def fam(self, path="", body=None):
        if self.family is None:
            self.login()
        return self.c.get("/api/v1/track", headers=self.family) if not path else self.c.post(f"/api/v1/track/{path}", json=body or {}, headers=self.family)

    def order(self):
        return next(o for o in self.c.get("/api/v1/orders", headers=self.auth).json() if o["id"] == self.id)

    def cooked(self, n):
        return any(x["reference"] == self.ref for x in self.c.get(f"/api/v1/kitchen/prep-sheet?date={d(n)}", headers=self.auth).json()["labels"])

    def cooked_days(self):
        return [n for n in range(-1, 25) if self.cooked(n)]


@pytest.fixture
def flow(client, reads, auth, at):  # noqa: F811
    return Flow(client, auth)


# ---- money first
def test_nothing_is_cooked_until_payment_is_confirmed(flow):
    flow.approve()
    assert flow.cooked_days() == [] and flow.order()["state"] == "PAY"
    assert flow.c.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=flow.auth).json()["awaiting_payment"] == 1
    assert flow.fam("payment", {"utr": "123456789012"}).json()["state"] == "CHECKING"
    assert flow.cooked_days() == []  # a customer saying "paid" is not payment
    flow.pay()
    assert flow.cooked_days() == [1, 2, 3, 4, 5, 6, 7] and flow.order()["state"] == "SCHEDULED"
    assert flow.c.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=flow.auth).json()["awaiting_payment"] == 0


@pytest.mark.parametrize("day,hour,first", [(0, 19, 1), (0, 20, 2), (3, 9, 4), (3, 21, 5)])
def test_late_payment_moves_the_start_and_never_loses_a_day(flow, at, day, hour, first):
    flow.approve()
    at(day, hour)
    flow.pay()
    assert flow.cooked_days() == list(range(first, first + 7))


def test_a_later_planned_start_is_kept(flow):
    flow.approve(start_date=d(5)).pay()
    assert flow.cooked_days() == list(range(5, 12))


def test_listed_price_is_used_and_can_be_changed_before_payment(flow):
    flow.approve()
    assert flow.order()["billing"]["amount"] == 1500
    assert flow.staff("payment", {"action": "amount", "amount": 1200}).json()["billing"]["amount"] == 1200
    assert flow.fam().json()["amount"] == 1200
    flow.pay()
    assert flow.staff("payment", {"action": "amount", "amount": 1}).status_code == 409


def test_price_on_request_needs_a_price(client, reads, auth, at):  # noqa: F811
    reads(primary_condition="jaundice")
    f = Flow(client, auth)
    assert f.staff("approve", {"dietitian_notes": "ok"}, "patch").status_code == 422
    with SessionLocal() as db:
        assert db.query(Billing).count() == 0
    f.approve(dietitian_notes="ok", amount=2400)
    assert f.fam().json()["amount"] == 2400


@pytest.mark.parametrize("amount", [0, -5, 100_001, 1.5, "abc"])
def test_bad_amounts(flow, amount):
    assert flow.staff("approve", {"amount": amount}, "patch").status_code == 422


def test_rejected_payment_tells_the_family_why(flow):
    flow.approve()
    flow.fam("payment", {"utr": "123456789012"})
    assert flow.staff("payment", {"action": "reject"}).status_code == 422
    assert flow.staff("payment", {"action": "reject", "note": "Not in our account yet"}).status_code == 200
    x = flow.fam().json()
    assert x["state"] == "PAY" and x["payment_note"] == "Not in our account yet" and x["upi"]
    assert flow.fam("payment", {"utr": "999999999999"}).json()["payment_note"] == ""


@pytest.mark.parametrize("utr", ["", "12345", "ABCDEFGHIJKL", "1234567890123", "12345678901a"])
def test_bad_utr(flow, utr):
    flow.approve()
    assert flow.fam("payment", {"utr": utr}).status_code == 422


def test_the_same_payment_number_on_two_orders_is_shown(client, reads, auth, at):  # noqa: F811
    a, b = Flow(client, auth).approve(), Flow(client, auth).approve()
    a.fam("payment", {"utr": "123456789012"})
    b.fam("payment", {"utr": "1234 5678 9012"})
    assert b.order()["billing"]["utr_used_on"] == [a.ref]


def test_payment_cannot_be_claimed_or_confirmed_twice_or_early(flow):
    assert flow.fam("payment", {"utr": "123456789012"}).status_code == 409
    assert flow.staff("payment", {"action": "confirm"}).status_code == 409
    flow.approve().pay()
    assert flow.staff("payment", {"action": "confirm"}).status_code == 409
    assert flow.fam("payment", {"utr": "123456789012"}).status_code == 409


# ---- UPI
def test_upi_link_has_only_money_and_reference(flow):
    x = flow.approve().fam().json()["upi"]
    q = {k: v[0] for k, v in parse_qs(urlparse(x["link"]).query).items()}
    assert x["link"].startswith("upi://pay?") and q == {"pa": "docdabba@testbank", "pn": "DocDabba", "am": "1500.00", "cu": "INR", "tn": flow.ref}
    assert x["qr"].startswith("data:image/svg+xml")


@pytest.mark.parametrize("bad", ["", "not-a-upi", "a@b&am=1", "x@y z", "javascript:1@a", "name@bank?x"])
def test_bad_upi_id_is_never_shown(flow, monkeypatch, bad):
    monkeypatch.setattr(settings, "UPI_ID", bad)
    x = flow.approve().fam().json()
    assert x["upi"] is None and x["amount"] == 1500


# ---- skipping
def test_skip_moves_the_plan_and_resume_puts_it_back(flow):
    flow.approve().pay()
    x = flow.fam("skip", {"date": d(3)}).json()
    assert flow.cooked_days() == [1, 2, 4, 5, 6, 7, 8] and x["skips_left"] == fulfilment.MAX_SKIPS - 1
    row = next(r for r in x["days"] if r["date"] == d(4))
    assert row["day"] == 3  # no menu is lost
    flow.fam("resume", {"date": d(3)})
    assert flow.cooked_days() == [1, 2, 3, 4, 5, 6, 7]


@pytest.mark.parametrize("hour,target,code", [(10, 1, 200), (19, 1, 200), (20, 1, 409), (23, 1, 409), (20, 2, 200), (10, 0, 409), (10, 8, 409), (10, 30, 409)])
def test_skip_obeys_the_8pm_lock(flow, at, hour, target, code):
    flow.approve().pay()
    at(0, hour)
    assert flow.fam("skip", {"date": d(target)}).status_code == code


def test_a_locked_skip_cannot_be_resumed(flow, at):
    flow.approve().pay()
    flow.fam("skip", {"date": d(2)})
    at(1, 20)
    assert flow.fam("resume", {"date": d(2)}).status_code == 409 and not flow.cooked(2)


def test_skips_are_limited_and_long_pauses_are_flagged(flow):
    flow.approve().pay()
    for n in range(1, 1 + fulfilment.MAX_SKIPS):
        assert flow.fam("skip", {"date": d(n)}).status_code == 200
    assert flow.fam("skip", {"date": d(8)}).status_code == 409
    assert flow.cooked_days() == list(range(8, 15)) and any("in a row" in w for w in flow.order()["warnings"])


@pytest.mark.parametrize("stage", ["review", "unpaid"])
def test_days_cannot_change_before_payment(flow, stage):
    if stage == "unpaid":
        flow.approve()
    assert flow.fam("skip", {"date": d(2)}).status_code == 409


def test_staff_can_skip_for_a_family_that_calls(flow):
    flow.approve().pay()
    assert flow.staff("skip", {"date": d(2)}).status_code == 200 and not flow.cooked(2)
    assert flow.staff("resume", {"date": d(2)}).status_code == 200 and flow.cooked(2)


# ---- cancelling and refunds
def test_cancel_before_approval_stops_the_order(flow):
    assert flow.fam("cancel").json()["state"] == "CANCELLED"
    assert flow.staff("approve", {}, "patch").status_code == 409
    assert flow.fam("cancel").status_code == 409


def test_cancel_before_payment_owes_nothing(flow):
    flow.approve()
    x = flow.fam("cancel").json()
    assert x["state"] == "CANCELLED" and x["refund_due"] == 0 and x["upi"] is None
    assert flow.staff("payment", {"action": "confirm"}).status_code == 409
    assert flow.fam("payment", {"utr": "123456789012"}).status_code == 409 and flow.cooked_days() == []


@pytest.mark.parametrize("day,hour,served", [(0, 10, 0), (0, 20, 1), (1, 10, 1), (3, 19, 3), (3, 20, 4), (5, 10, 5)])
def test_refund_is_for_unlocked_days_only(flow, at, day, hour, served):
    flow.approve().pay()
    at(day, hour)
    promised = flow.fam().json()["refund_if_cancelled"]
    x = flow.fam("cancel", {"reason": "Better now"}).json()
    assert x["refund_due"] == promised == round(1500 * (7 - served) / 7)
    assert flow.cooked_days() == list(range(1, 1 + served))  # a locked day is still cooked and delivered


def test_nothing_to_cancel_when_every_day_is_locked(flow, at):
    flow.approve().pay()
    at(6, 20)
    assert flow.fam().json()["can_cancel"] is False and flow.fam("cancel").status_code == 409
    at(8, 10)
    assert flow.fam().json()["state"] == "DONE" and flow.fam("cancel").status_code == 409


def test_money_found_after_cancelling_is_fully_refunded_and_never_cooked(flow, at):
    flow.approve()
    flow.fam("payment", {"utr": "123456789012"})
    at(0, 21)  # day 1 is already past its lock
    flow.fam("cancel")
    assert flow.pay().order()["billing"]["refund_due"] == 1500 and flow.cooked_days() == []


def test_payment_and_cancellation_in_the_same_instant(flow, at, monkeypatch):
    """Windows can give two events the same time. The order of events must not depend on it."""
    same = dt.datetime(2026, 12, 1, 15, 0, tzinfo=dt.timezone.utc)
    monkeypatch.setattr(fulfilment, "utcnow", lambda: same)
    flow.approve()
    flow.fam("payment", {"utr": "123456789012"})
    at(0, 21)
    flow.fam("cancel")
    with SessionLocal() as db:
        db.query(Cancellation).update({"at": same})
        db.commit()
    assert flow.pay().order()["billing"]["refund_due"] == 1500 and flow.cooked_days() == []


def test_refund_is_recorded_once(flow):
    flow.approve().pay()
    assert flow.staff("refund", {"reference": "R123"}).status_code == 409
    flow.fam("cancel")
    r = flow.staff("refund", {"reference": "R123"}).json()["billing"]
    assert r["refund_amount"] == 1500 and r["refund_due"] == 0 and r["refunded_by"] == "Test Dietitian"
    assert flow.staff("refund", {"reference": "R124"}).status_code == 409
    assert flow.fam().json()["refunded"] == 1500


def test_staff_cancel_needs_a_reason(flow):
    flow.approve()
    assert flow.staff("cancel", {"reason": " "}).status_code == 422
    assert flow.staff("cancel", {"reason": "Duplicate order"}).json()["cancellation"]["by"] == "Test Dietitian"


def test_shares_always_add_up():
    for amount, n in itertools.product((1, 99, 1500, 1800, 2200, 99_999), range(8)):
        assert 0 <= fulfilment.share(amount, n) <= amount
        assert abs(fulfilment.share(amount, n) + fulfilment.share(amount, 7 - n) - amount) <= 1
    assert fulfilment.share(1500, 7) == 1500 and fulfilment.share(1500, 0) == 0


# ---- the promise behind all of it
def test_a_locked_day_never_changes_whatever_anyone_does(client, reads, auth, at):  # noqa: F811
    """Random skips, resumes and cancels over many weeks: once a day locks, whether it is cooked is fixed for ever."""
    for seed in range(12):
        rng = random.Random(seed)
        at(0)
        f = Flow(client, auth).approve().pay()
        frozen: dict[int, bool] = {}
        for day in range(16):
            for hour in (9, 19, 21):
                at(day, hour)
                f.login()
                for _ in range(2):
                    what = rng.choices(["skip", "resume", "cancel"], [6, 5, 0.25])[0]
                    r = f.fam(what, {"date": d(rng.randint(0, 15))} if what != "cancel" else {})
                    assert r.status_code in (200, 409)
                lock = (dates.first_delivery_date() - T0.date()).days
                with SessionLocal() as db:
                    cooked = set(fulfilment.days_of(fulfilment.one(db, db.get(Order, f.id))))
                for n in range(lock):
                    now = T0.date() + dt.timedelta(days=n) in cooked
                    assert frozen.setdefault(n, now) == now, (seed, day, hour, n)
        with SessionLocal() as db:
            x = fulfilment.one(db, db.get(Order, f.id))
            total = len(f.cooked_days())
            assert total == 7 if x.cancellation is None else total <= 7


# ---- deliveries
def test_deliveries_list_and_marks(flow, at):
    flow.approve().pay()
    at(1, 9)
    sheet = flow.c.get("/api/v1/deliveries", headers=flow.auth).json()
    assert [s["reference"] for s in sheet["stops"]] == [flow.ref]
    assert not {"extraction", "draft", "allergies", "morning", "medicines"} & set(sheet["stops"][0])

    def mark(n, box, state, note=""):
        return flow.c.post("/api/v1/deliveries", json=dict(order_id=flow.id, date=d(n), box=box, state=state, note=note), headers=flow.auth)
    assert mark(1, "morning", "DELIVERED").json()["stops"][0]["morning_state"] == "DELIVERED"
    assert mark(1, "evening", "MISSED").status_code == 422
    assert mark(1, "evening", "MISSED", "Door locked").json()["stops"][0]["evening_note"] == "Door locked"
    assert mark(1, "evening", "DELIVERED").json()["stops"][0]["evening_state"] == "DELIVERED"
    assert mark(1, "evening", None).json()["stops"][0]["evening_state"] is None
    assert mark(2, "morning", "DELIVERED").status_code == 409  # tomorrow
    assert mark(0, "morning", "DELIVERED").status_code == 409  # not a service day
    assert mark(1, "lunch", "DELIVERED").status_code == 422
    assert flow.fam().json()["days"][0]["morning_state"] == "DELIVERED"


def test_unpaid_orders_are_not_on_the_delivery_list(flow, at):
    flow.approve()
    at(1)
    assert flow.c.get("/api/v1/deliveries", headers=flow.auth).json()["stops"] == []


# ---- who can see what
@pytest.mark.parametrize("ref", ["{}", "{}", " dd {} ", "{}"])
def test_family_signs_in_with_reference_and_phone(flow, ref):
    bare = flow.ref[3:]
    for typed in (flow.ref, bare, bare.lower(), f" dd-{bare.lower()} ", f"DD {bare}"):
        for phone in ("9876543210", "+91 98765 43210", "09876543210"):
            assert flow.c.post("/api/v1/track", json={"reference": typed, "phone": phone}).status_code == 200


def test_a_wrong_phone_and_a_wrong_reference_look_the_same(flow):
    a = flow.c.post("/api/v1/track", json={"reference": flow.ref, "phone": "9876543211"})
    b = flow.c.post("/api/v1/track", json={"reference": "DD-ZZZZZZ", "phone": PHONE})
    assert a.status_code == b.status_code == 404 and a.json() == b.json()


def test_unconfirmed_scan_cannot_be_tracked(client, reads, at):  # noqa: F811
    s = scan(client).json()
    assert client.post("/api/v1/track", json={"reference": s["reference"], "phone": PHONE}).status_code == 404


def test_guessing_is_locked_per_connection_and_per_booking(flow, monkeypatch):
    for n in range(10):
        assert flow.c.post("/api/v1/track", json={"reference": flow.ref, "phone": f"98765432{n:02d}"}).status_code in (404, 200)
    main.track_failures.hits.clear()  # a new connection
    for n in range(12, 30):
        flow.c.post("/api/v1/track", json={"reference": flow.ref, "phone": f"98765432{n:02d}"})
        main.track_failures.hits.clear()
    assert flow.c.post("/api/v1/track", json={"reference": flow.ref, "phone": PHONE}).status_code == 429


def test_family_page_hides_medical_and_contact_details(client, reads, auth, at):  # noqa: F811
    reads(comorbidities=["diabetes"], lab_flags=["HbA1c 7.8%"], diagnosis_as_written="Enteric fever")
    f = Flow(client, auth).approve().pay()
    text = json.dumps(f.fam().json())
    for private in ("Enteric", "HbA1c", "9876543210", "Station Road", "Patient", "extraction", "medications"):
        assert private not in text, private


def test_tokens_do_not_cross_over(client, reads, auth, at):  # noqa: F811
    a, b = Flow(client, auth).approve(), Flow(client, auth).approve()
    a.login()
    assert client.get("/api/v1/orders", headers=a.family).status_code == 401  # family token on the dashboard
    assert client.get("/api/v1/track", headers=auth).status_code == 401  # staff token on the family page
    payload, sig = a.family["Authorization"].split()[1].split(".")
    forged = base64.urlsafe_b64encode(json.dumps({"order": b.id, "exp": 99999999999}).encode()).decode()
    assert client.get("/api/v1/track", headers={"Authorization": f"Bearer {forged}.{sig}"}).status_code == 401
    for junk in ("", "Bearer", "Bearer x", "Bearer x.y", "Basic a.b"):
        assert client.get("/api/v1/track", headers={"Authorization": junk}).status_code == 401


def test_family_session_expires(flow, monkeypatch):
    monkeypatch.setattr(settings, "FAMILY_SESSION_SECONDS", -5)
    flow.login()
    assert flow.fam().status_code == 401


def test_whatsapp_text_for_customers_has_no_medical_words(client, reads, auth, at):  # noqa: F811
    reads(comorbidities=["diabetes"], diagnosis_as_written="Enteric fever")
    f = Flow(client, auth)
    for step in (lambda: f, f.approve, f.pay):
        step()
        url = f.order()["customer_whatsapp_url"]
        assert url.startswith("https://wa.me/919876543210?text=")
        assert not any(w in url.lower() for w in ("typhoid", "enteric", "diabet", "fever", "test%20patient"))


# ---- orders from before payments existed
def test_old_approved_orders_get_a_bill(flow, at):
    flow.approve()
    with SessionLocal() as db:
        db.query(Billing).delete()
        db.commit()
    o = flow.order()
    assert o["state"] == "PAY" and o["billing"]["amount"] == 1500
    flow.pay()
    assert flow.cooked_days() == [1, 2, 3, 4, 5, 6, 7]


def test_late_payment_warns_the_dietitian(flow, at):
    flow.approve()
    with SessionLocal() as db:
        o = db.get(Order, flow.id)
        o.approved_at = o.approved_at - dt.timedelta(days=5)
        db.commit()
    flow.pay()
    assert any("stage still fits" in w for w in flow.order()["warnings"])


def test_no_rows_left_behind_by_refused_actions(flow):
    flow.fam("skip", {"date": d(2)})
    flow.staff("refund", {"reference": "R123"})
    with SessionLocal() as db:
        assert db.query(Skip).count() == db.query(Cancellation).count() == 0


def test_plan_days_constant():
    assert PLAN_DAYS == 7
