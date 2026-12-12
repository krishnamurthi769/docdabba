"""Personal staff accounts: only a dietitian account approves food; riders and cooks see only their own work."""
import pytest
from fastapi.testclient import TestClient

import main
import settings
from database import Base, engine
from tests.test_api import confirmed, reads  # noqa: F401  (fixture)

ACCOUNTS = settings._accounts("Meena R|dietitian|111111|KA-RD-77; Kavya|ops|222222; Amma|kitchen|333333; Ravi|rider|444444; Weak|ops|12")


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    main.login_failures.hits.clear()
    main.scan_limit.hits.clear()
    for limit in main.form_limits.values():
        limit.hits.clear()
    monkeypatch.setattr(settings, "STAFF_ACCOUNTS", ACCOUNTS)


@pytest.fixture
def client():
    with TestClient(main.app) as c:
        yield c


def sign_in(client, name, pin):
    r = client.post("/api/v1/admin/login", json={"name": name, "pin": pin})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['token']}"}, r.json()["role"]


def test_accounts_parse_and_weak_pins_are_left_out():
    assert set(ACCOUNTS) == {"meena r", "kavya", "amma", "ravi"}
    assert ACCOUNTS["meena r"]["registration_no"] == "KA-RD-77"


def test_shared_pin_stops_working_once_accounts_exist(client):
    assert client.post("/api/v1/admin/login", json={"name": "Anyone", "pin": "482913"}).status_code == 401
    old = {"Authorization": f"Bearer {main.make_token('Anyone')}"}  # a token from before accounts were set
    assert client.get("/api/v1/orders", headers=old).status_code == 401


def test_wrong_pin_or_unknown_name(client):
    assert client.post("/api/v1/admin/login", json={"name": "Kavya", "pin": "111111"}).status_code == 401
    assert client.post("/api/v1/admin/login", json={"name": "Nobody", "pin": "222222"}).status_code == 401


def test_name_is_taken_from_the_account(client):
    r = client.post("/api/v1/admin/login", json={"name": "  meena r ", "pin": "111111"})
    assert r.json()["name"] == "Meena R" and r.json()["role"] == "dietitian"


def test_only_a_dietitian_approves_and_the_record_names_the_registration(client, reads):  # noqa: F811
    s, _ = confirmed(client)
    url = f"/api/v1/orders/{s['order_id']}/approve"
    for name, pin in (("Kavya", "222222"), ("Amma", "333333"), ("Ravi", "444444")):
        headers, _ = sign_in(client, name, pin)
        assert client.patch(url, json={}, headers=headers).status_code == 403
    headers, role = sign_in(client, "Meena R", "111111")
    assert role == "dietitian"
    assert client.patch(url, json={}, headers=headers).status_code == 200
    order = next(o for o in client.get("/api/v1/orders", headers=headers).json() if o["id"] == s["order_id"])
    assert order["approved_by"] == "Meena R (Reg. KA-RD-77)"


@pytest.mark.parametrize("who,pin,allowed,refused", [
    ("Ravi", "444444", ["/api/v1/deliveries"], ["/api/v1/orders", "/api/v1/kitchen/prep-sheet", "/api/v1/messages"]),
    ("Amma", "333333", ["/api/v1/kitchen/prep-sheet", "/api/v1/cooking-help/requests"], ["/api/v1/orders", "/api/v1/deliveries", "/api/v1/privacy"]),
    ("Kavya", "222222", ["/api/v1/orders", "/api/v1/deliveries", "/api/v1/kitchen/prep-sheet", "/api/v1/messages"], ["/api/v1/orders/x/template?protocol=typhoid"]),
])
def test_each_role_sees_only_its_work(client, who, pin, allowed, refused):
    headers, _ = sign_in(client, who, pin)
    for url in allowed:
        assert client.get(url, headers=headers).status_code == 200, url
    for url in refused:
        assert client.get(url, headers=headers).status_code == 403, url


def test_removed_account_is_signed_out(client, monkeypatch):
    headers, _ = sign_in(client, "Ravi", "444444")
    monkeypatch.setattr(settings, "STAFF_ACCOUNTS", {k: v for k, v in ACCOUNTS.items() if k != "ravi"})
    assert client.get("/api/v1/deliveries", headers=headers).status_code == 401
