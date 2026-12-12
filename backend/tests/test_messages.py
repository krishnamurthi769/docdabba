"""WhatsApp messages: what is said when, never twice, never medical, sent by hand or automatically."""
import json

import httpx
import pytest

import notify
import privacy
import settings
from database import Message, SessionLocal
from test_api import auth, clean, client, reads  # noqa: F401
from test_fulfilment import Flow, at, d, fresh  # noqa: F401
from test_whatsapp_taste import BASE, book


def queued(client, auth):  # noqa: F811
    return client.get("/api/v1/messages", headers=auth).json()


def events(client, auth):  # noqa: F811
    return [m["event"] for m in queued(client, auth)["messages"] if m["state"] == "PENDING"]


# ---- what is said, and when
def test_a_whole_plan_sends_the_right_messages_in_order(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth)
    assert events(client, auth) == ["plan_received"]
    f.approve()
    f.fam("payment", {"utr": "123456789012"})
    f.staff("payment", {"action": "reject", "note": "Amount was Rs 1"})
    f.fam("payment", {"utr": "123456789013"})
    f.pay()
    f.staff("skip", {"date": d(3)})
    at(1, 9)
    mark = lambda n, box, state, note="": client.post("/api/v1/deliveries", json=dict(order_id=f.id, date=d(n), box=box, state=state, note=note), headers=auth)  # noqa: E731
    mark(1, "morning", "MISSED", "Door locked")
    at(8, 21)
    mark(8, "evening", "DELIVERED")
    got = events(client, auth)
    assert got == ["plan_received", "plan_approved", "payment_not_received", "payment_received", "day_skipped", "box_missed", "plan_complete"], got
    bodies = {m["event"]: m["body"] for m in queued(client, auth)["messages"]}
    assert "Rs 1,500" in bodies["plan_approved"] and "http://localhost:3000/track" in bodies["plan_approved"] and f.ref in bodies["plan_approved"]
    assert "Amount was Rs 1" in bodies["payment_not_received"]
    assert bodies["day_skipped"].startswith("Hello Test,") and "ends on" in bodies["day_skipped"]


@pytest.mark.parametrize("paid", [False, True])
def test_cancelling_says_whether_money_comes_back(client, reads, auth, at, paid):  # noqa: F811
    f = Flow(client, auth).approve()
    if paid:
        f.pay()
    f.fam("cancel")
    last = events(client, auth)[-1]
    assert last == ("cancelled_refund" if paid else "cancelled")
    if paid:
        assert "Rs 1,500" in queued(client, auth)["messages"][-1]["body"]
        f.staff("refund", {"reference": "RF-9"})
        assert events(client, auth)[-1] == "refund_sent"


def test_typed_in_orders_get_a_message_too(client, auth):  # noqa: F811
    client.post("/api/v1/orders/manual", json=BASE, headers=auth)
    assert events(client, auth) == ["plan_received"]


def test_taste_box_messages(client, auth, at):  # noqa: F811
    book(client)
    row = client.get("/api/v1/taste/orders", headers=auth).json()[0]
    url = f"/api/v1/taste/orders/{row['id']}"
    client.post(url, json={"action": "confirm"}, headers=auth)
    at(1, 19)
    client.post(url, json={"action": "deliver"}, headers=auth)
    assert events(client, auth) == ["taste_requested", "taste_confirmed", "taste_delivered"]
    confirmed = next(m["body"] for m in queued(client, auth)["messages"] if m["event"] == "taste_confirmed")
    assert "as we told you on the call" in confirmed


def test_never_twice(client, reads, auth, at):  # noqa: F811
    s, _ = __import__("test_api").confirmed(client)
    client.post(f"/api/v1/orders/{s['order_id']}/confirm", json={"confirm_token": s["confirm_token"]})
    assert events(client, auth) == ["plan_received"]


def test_no_message_ever_names_an_illness_medicine_or_food(client, reads, auth, at):  # noqa: F811
    reads(comorbidities=["diabetes"], diagnosis_as_written="Enteric fever")
    f = Flow(client, auth).approve().pay()
    f.fam("cancel")
    for m in queued(client, auth)["messages"]:
        assert not notify._FORBIDDEN_WORDS.search(m["body"]), m["body"]
        assert "khichdi" not in m["body"].lower() and "Cifran" not in m["body"]


def test_every_template_is_filled_completely():
    for event, text in notify.TEMPLATES.items():
        n = text.count("{{")
        assert notify.render(event, [f"v{i}" for i in range(n)]).count("{{") == 0
        assert len(text) < 1024  # Meta's limit for a template body


# ---- sending by hand
def test_staff_mark_messages_sent_or_skip_them(client, reads, auth, at):  # noqa: F811
    Flow(client, auth)
    m = queued(client, auth)["messages"][0]
    assert not queued(client, auth)["automatic"] and queued(client, auth)["waiting"] == 1
    assert client.post(f"/api/v1/messages/{m['id']}", json={"action": "sent"}, headers=auth).json()["state"] == "SENT"
    assert client.post(f"/api/v1/messages/{m['id']}", json={"action": "skip"}, headers=auth).status_code == 409
    assert client.post(f"/api/v1/messages/{m['id']}", json={"action": "retry"}, headers=auth).status_code == 409
    assert queued(client, auth)["waiting"] == 0


def test_messages_are_staff_only(client):  # noqa: F811
    assert client.get("/api/v1/messages").status_code == 401
    assert client.post("/api/v1/messages/1", json={"action": "sent"}).status_code == 401


# ---- sending automatically
@pytest.fixture
def meta(monkeypatch):
    """A stand-in for Meta's WhatsApp Cloud API."""
    seen, replies = [], []

    def handler(request):
        seen.append(request)
        status, body = replies.pop(0) if replies else (200, {"messages": [{"id": "wamid.test"}]})
        return httpx.Response(status, json=body)

    monkeypatch.setattr(settings, "WHATSAPP_TOKEN", "test-token")
    monkeypatch.setattr(settings, "WHATSAPP_PHONE_NUMBER_ID", "1234567890")
    client = httpx.Client(transport=httpx.MockTransport(handler))

    def send():
        with SessionLocal() as db:
            return notify.send_pending(db, client)

    return seen, replies, send


def test_automatic_sending_uses_approved_templates(client, reads, auth, at, meta):  # noqa: F811
    seen, _, send = meta
    f = Flow(client, auth).approve()
    assert queued(client, auth)["automatic"] and queued(client, auth)["waiting"] == 0  # nothing for staff to do
    assert send() == 2
    first = json.loads(seen[0].content)
    assert str(seen[0].url) == "https://graph.facebook.com/v23.0/1234567890/messages"
    assert seen[0].headers["Authorization"] == "Bearer test-token"
    assert first["to"] == "919876543210" and first["type"] == "template"
    assert first["template"]["name"] == "docdabba_plan_received" and first["template"]["language"] == {"code": "en"}
    assert [p["text"] for p in first["template"]["components"][0]["parameters"]] == ["Test", f.ref]
    assert send() == 0  # never sent twice
    assert {m["state"] for m in queued(client, auth)["messages"]} == {"SENT"}


def test_a_refused_message_goes_to_staff_without_leaking_the_token(client, reads, auth, at, meta):  # noqa: F811
    _, replies, send = meta
    replies.append((400, {"error": {"code": 132001, "type": "OAuthException", "error_user_title": "Template name does not exist"}}))
    Flow(client, auth)
    send()
    m = queued(client, auth)["messages"][0]
    assert m["state"] == "FAILED" and m["error"].startswith("132001") and "test-token" not in json.dumps(m)
    assert queued(client, auth)["waiting"] == 1
    assert client.post(f"/api/v1/messages/{m['id']}", json={"action": "retry"}, headers=auth).json()["state"] == "PENDING"
    send()
    assert queued(client, auth)["messages"][0]["state"] == "SENT"


def test_a_busy_service_is_tried_three_times(client, reads, auth, at, meta):  # noqa: F811
    _, replies, send = meta
    replies.extend([(503, {}), (503, {}), (503, {})])
    Flow(client, auth)
    for _ in range(3):
        send()
    assert queued(client, auth)["messages"][0]["state"] == "FAILED"


def test_a_network_error_never_breaks_anything(client, reads, auth, at, monkeypatch):  # noqa: F811
    monkeypatch.setattr(settings, "WHATSAPP_TOKEN", "t")
    monkeypatch.setattr(settings, "WHATSAPP_PHONE_NUMBER_ID", "1")

    def down(_request):
        raise httpx.ConnectError("no network")

    Flow(client, auth)
    with SessionLocal() as db:
        assert notify.send_pending(db, httpx.Client(transport=httpx.MockTransport(down))) == 0
        assert db.query(Message).one().attempts == 1


# ---- privacy
def test_messages_go_when_the_order_is_erased(client, reads, auth, at):  # noqa: F811
    f = Flow(client, auth)
    f.fam("erase", {"confirm": "DELETE"})
    with SessionLocal() as db:
        assert db.query(Message).count() == 0
    assert Message in privacy.OWNED
