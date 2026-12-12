"""Single items without a plan: ganji, kanji, ragi malt, moong soup, a hot-water flask. Called to confirm, paid at the door."""
import datetime as dt

import privacy
import settings
from database import Message, SessionLocal, TasteItems, TasteOrder
from test_api import auth, clean, client  # noqa: F401
from test_fulfilment import at, d  # noqa: F401
from test_messages import queued


def order(client, **change):  # noqa: F811
    body = dict(name="Ravi Test", phone="98765 43210", address="4 Test Lane, Sampleville", allergies="", date=d(1), slot="morning",
                items={"ganji": 2, "hot_water": 1}, consent=True)
    return client.post("/api/v1/items", json={**body, **change})


def test_menu_lists_items_with_prices_only_when_set(client, monkeypatch, at):  # noqa: F811
    monkeypatch.setattr(settings, "ITEM_PRICES", {"ganji": 40})
    info = client.get("/api/v1/items").json()
    prices = {i["code"]: i["price"] for i in info["items"]}
    assert prices["ganji"] == 40 and prices["hot_water"] is None and info["max_quantity"] == 4 and info["dates"]


def test_order_reaches_desk_kitchen_and_delivery(client, auth, at, monkeypatch):  # noqa: F811
    monkeypatch.setattr(settings, "ITEM_PRICES", {"ganji": 40, "hot_water": 20})
    r = order(client)
    assert r.status_code == 201, r.text
    assert r.json()["reference"].startswith("IT-") and r.json()["price"] == 100
    row = client.get("/api/v1/taste/orders", headers=auth).json()[0]
    assert row["items"] == ["2 x Thin ganji (rice water)", "Hot water flask, 1 litre"]
    assert client.post(f"/api/v1/taste/orders/{row['id']}", json={"action": "confirm"}, headers=auth).status_code == 200
    sheet = client.get(f"/api/v1/kitchen/prep-sheet?date={d(1)}", headers=auth).json()
    counts = {c["dish"]: c["portions"] for c in sheet["morning"]}
    assert counts == {"Thin ganji (rice water)": 2, "Hot water flask, 1 litre": 1}
    assert sheet["labels"][0]["stage_label"] == "Single items"
    stops = client.get(f"/api/v1/deliveries?date={d(1)}", headers=auth).json()["taste"]
    assert stops[0]["items"] and stops[0]["reference"] == r.json()["reference"]
    events = [m["event"] for m in queued(client, auth)["messages"]]
    assert events == ["item_requested", "item_confirmed"]
    assert "Rs 100" in queued(client, auth)["messages"][-1]["body"]


def test_unpriced_items_are_priced_on_the_call(client, at):  # noqa: F811
    assert order(client).json()["price"] is None


def test_family_can_track_and_cancel(client, auth, at):  # noqa: F811
    ref = order(client).json()["reference"]
    seen = client.post("/api/v1/track", json={"reference": ref.lower().replace("-", ""), "phone": "9876543210"}).json()["taste"]
    assert [m["name"] for m in seen["menu"]] == ["2 x Thin ganji (rice water)", "Hot water flask, 1 litre"]
    r = client.post("/api/v1/taste/cancel", json={"reference": ref, "phone": "9876543210", "reason": "Not needed"})
    assert r.json()["state"] == "CANCELLED"
    assert [m["event"] for m in queued(client, auth)["messages"]][-1] == "item_cancelled"


def test_refusals(client, at):  # noqa: F811
    assert order(client, items={}).status_code == 409
    assert order(client, allergies="milk", items={"ganji": 1}, date=d(2)).status_code == 201  # ganji has no milk
    assert order(client, items={"biryani": 1}).status_code == 409
    assert order(client, items={"ganji": 5}).status_code == 409
    assert order(client, date=d(30)).status_code == 409
    assert order(client).status_code == 201
    assert order(client).status_code == 409  # same number, same time
    assert order(client, slot="evening").status_code == 201


def test_old_item_orders_are_deleted(client, auth, at):  # noqa: F811
    order(client)
    with SessionLocal() as db:
        db.query(TasteOrder).update({TasteOrder.date: dt.date(2000, 1, 1)})
        db.commit()
        privacy.apply_retention(db)
        assert db.query(TasteOrder).count() == db.query(TasteItems).count() == 0
        assert db.query(Message).count() == 0
