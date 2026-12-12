import base64
import datetime as dt
import io
import tempfile
import threading

import pytest
from fastapi.testclient import TestClient
from PIL import Image

import kitchen
import main
import mock_openai
import settings
import vision
from conftest import make_extraction, med
from database import Base, Order, SessionLocal, engine, utcnow


def photo(size=(900, 1200), fmt="JPEG", exif=False) -> bytes:
    img, out = Image.new("RGB", size, "white"), io.BytesIO()
    kw = {}
    if exif:
        e = Image.Exif()
        e[0x010E] = "SECRET-EXIF"
        kw["exif"] = e
    img.save(out, fmt, **kw)
    return out.getvalue()


FORM = dict(
    consent_granted="true", patient_name="Test Patient", phone="98765 43210", address="12 Station Road, Yadgir"
)


@pytest.fixture(autouse=True)
def clean():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    for limit in (main.scan_limit, main.login_failures, *main.form_limits.values()):
        limit.hits.clear()


@pytest.fixture
def client():
    with TestClient(main.app) as c:
        yield c


@pytest.fixture
def reads(monkeypatch):
    """Choose what the reader returns."""

    def set_(**changes):
        monkeypatch.setattr(vision, "read_document", lambda files: (vision.open_pages(files), make_extraction(**changes))[1])

    set_()
    return set_


def scan(client, data=None, image=None, name="rx.jpg"):
    return client.post(
        "/api/v1/scan-prescription",
        data={**FORM, **(data or {})},
        files={"file": (name, image or photo(), "image/jpeg")},
    )


def confirmed(client, **kw):
    s = scan(client, **kw).json()
    r = client.post(f"/api/v1/orders/{s['order_id']}/confirm", json={"confirm_token": s["confirm_token"]})
    assert r.status_code == 200, r.text
    return s, r.json()


@pytest.fixture
def auth(client):
    r = client.post("/api/v1/admin/login", json={"pin": "482913", "name": "Test Dietitian"})
    return {"Authorization": f"Bearer {r.json()['token']}"}


# ---- consent and input
@pytest.mark.parametrize("value,code", [("false", 400), (None, 422), ("", 422)])
def test_no_consent_no_scan(client, monkeypatch, value, code):
    monkeypatch.setattr(vision, "read_document", lambda _f: pytest.fail("image was sent without consent"))
    data = {k: v for k, v in {**FORM, "consent_granted": value}.items() if v is not None}
    r = client.post("/api/v1/scan-prescription", data=data, files={"file": ("a.jpg", photo(), "image/jpeg")})
    assert r.status_code == code


@pytest.mark.parametrize("change", [{"phone": "12345"}, {"phone": "5876543210"}, {"address": "x"}, {"patient_name": " "}])
def test_bad_fields(client, reads, change):
    assert scan(client, data=change).status_code == 422


@pytest.mark.parametrize(
    "image", [b"not an image", photo(fmt="GIF"), photo(size=(50, 50)), b"<svg xmlns='http://www.w3.org/2000/svg'/>"]
)
def test_bad_images(client, reads, image):
    assert scan(client, image=image).status_code == 422


def test_oversize_body_is_refused(client, reads):
    assert scan(client, image=b"x" * (settings.MAX_BODY_BYTES + 10)).status_code == 413


def test_png_with_transparency_and_exif_is_cleaned():
    img, out = Image.new("RGBA", (400, 400), (0, 0, 0, 0)), io.BytesIO()
    img.save(out, "PNG")
    assert vision.open_pages([out.getvalue()])[0].getpixel((200, 200)) == 255
    page = vision.open_pages([photo(exif=True)])[0]
    for url in vision.views(page, True, True) + vision.views(page, False, True):
        assert b"SECRET-EXIF" not in base64.b64decode(url.split(",")[1])


# ---- the image never touches the disk
def test_large_upload_stays_in_memory(client, reads, monkeypatch):
    real = tempfile.SpooledTemporaryFile.rollover
    rolled = []
    monkeypatch.setattr(tempfile.SpooledTemporaryFile, "rollover", lambda s: (rolled.append(1), real(s)))
    noise = io.BytesIO()
    Image.effect_noise((2400, 2400), 100).convert("RGB").save(noise, "JPEG", quality=95)
    assert len(noise.getvalue()) > 2_000_000
    assert scan(client, image=noise.getvalue()).status_code == 201
    assert rolled == []


def test_no_image_column_exists():
    assert not [c.name for t in Base.metadata.tables.values() for c in t.columns if "image" in c.name]


# ---- real SDK over HTTP
@pytest.fixture
def wire(monkeypatch):
    mock_openai.Handler.seen, mock_openai.Handler.status = [], 200
    mock_openai.Handler.reply, mock_openai.Handler.choose = mock_openai.TYPHOID, None
    server = mock_openai.serve()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OPENAI_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
    yield mock_openai.Handler
    server.shutdown()


def test_wire_request_and_parse(client, wire):
    r = scan(client)
    assert r.status_code == 201, r.text
    assert len(wire.seen) == 2  # two independent readings
    for sent in wire.seen:
        assert sent["model"] == "gpt-4o" and sent["temperature"] == 0.0 and sent["store"] is False
        assert sent["text"]["format"]["type"] == "json_schema" and sent["text"]["format"]["strict"] is True
        pictures = [c for c in sent["input"][0]["content"] if c["type"] == "input_image"]
        assert pictures and all(p["image_url"].startswith("data:image/webp;base64,") for p in pictures)
        assert "Test Patient" not in str(sent) and "98765" not in str(sent) and "Yadgir" not in str(sent)
    with SessionLocal() as db:
        saved = db.query(Order).one().extraction
    assert "lines" not in saved and "Tab Cifran 500 1-0-1" not in str(saved)  # the transcript is not kept
    draft = r.json()["draft"]
    assert draft["starting_stage"] == "stage_2" and len(draft["plan"]) == 7
    assert len(draft["sticker_alerts"]) == 1 and len(draft["kitchen_modifiers"]) == 2


@pytest.mark.parametrize("reply", [None, "{not json", '{"document_type": "prescription"}'])
def test_wire_refusal_or_garbage_is_502_and_saves_nothing(client, wire, reply):
    wire.reply = reply
    assert scan(client).status_code == 502
    with SessionLocal() as db:
        assert db.query(Order).count() == 0


def test_wire_outage_is_502(client, wire):
    wire.status = 500
    assert scan(client).status_code == 502


def test_missing_key_is_503(client, monkeypatch):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
    assert scan(client).status_code == 503


# ---- confirm
def test_confirm_flow_and_whatsapp_has_no_medical_details(client, reads, auth):
    reads(medications=[med("Cifran", "fluoroquinolone")], comorbidities=["diabetes"])
    s, c = confirmed(client)
    assert c["status"] == "PENDING_DIETITIAN_APPROVAL"
    assert c["whatsapp_url"].startswith("https://wa.me/919000000000?text=")
    assert "Cifran" not in c["whatsapp_url"] and "diabet" not in c["whatsapp_url"].lower()
    assert s["reference"] in c["whatsapp_url"]


def test_confirm_needs_the_token(client, reads):
    s = scan(client).json()
    r = client.post(f"/api/v1/orders/{s['order_id']}/confirm", json={"confirm_token": "x" * 43})
    assert r.status_code == 404


def test_blocked_scan_stays_manual_after_confirm(client, reads):
    reads(primary_condition="dengue")
    assert confirmed(client)[1]["status"] == "MANUAL_REVIEW_REQUIRED"


def test_confirm_cannot_reopen_an_approved_order(client, reads, auth):
    s, _ = confirmed(client)
    assert client.patch(f"/api/v1/orders/{s['order_id']}/approve", json={}, headers=auth).status_code == 200
    r = client.post(f"/api/v1/orders/{s['order_id']}/confirm", json={"confirm_token": s["confirm_token"]})
    assert r.json()["status"] == "APPROVED"


def test_unconfirmed_scans_are_hidden_and_purged(client, reads, auth):
    scan(client)
    assert client.get("/api/v1/orders", headers=auth).json() == []
    with SessionLocal() as db:
        db.query(Order).update({"created_at": utcnow() - dt.timedelta(hours=25)})
        db.commit()
        main.purge_unconfirmed(db)
        assert db.query(Order).count() == 0


# ---- admin gate
@pytest.mark.parametrize(
    "method,path",
    [
        ("get", "/api/v1/orders"),
        ("get", "/api/v1/kitchen/prep-sheet"),
        ("get", "/api/v1/deliveries"),
        ("post", "/api/v1/deliveries"),
        ("post", "/api/v1/orders/x/payment"),
        ("post", "/api/v1/orders/x/refund"),
        ("post", "/api/v1/orders/x/cancel"),
        ("post", "/api/v1/orders/x/skip"),
        ("post", "/api/v1/orders/x/resume"),
        ("get", "/api/v1/track"),
        ("post", "/api/v1/track/payment"),
        ("post", "/api/v1/track/cancel"),
        ("get", "/api/v1/kitchen/dates"),
        ("get", "/api/v1/tasting-box"),
        ("get", "/api/v1/admin/protocols"),
        ("get", "/api/v1/orders/x/template?protocol=typhoid"),
        ("patch", "/api/v1/orders/x/approve"),
    ],
)
@pytest.mark.parametrize("header", [None, "Bearer", "Bearer x.y", "Bearer é.é", "Basic abc"])
def test_admin_routes_are_closed(client, method, path, header):
    kw = {"headers": {"Authorization": header.encode("latin-1")}} if header else {}
    if method == "patch":
        kw["json"] = {}
    assert getattr(client, method)(path, **kw).status_code == 401


def test_tampered_and_expired_tokens(client, monkeypatch):
    token = main.make_token("A")
    payload, sig = token.split(".")
    forged = base64.urlsafe_b64encode(b'{"name":"B","exp":99999999999}').decode()
    assert client.get("/api/v1/orders", headers={"Authorization": f"Bearer {forged}.{sig}"}).status_code == 401
    monkeypatch.setattr(settings, "ADMIN_SESSION_SECONDS", -5)
    assert client.get("/api/v1/orders", headers={"Authorization": f"Bearer {main.make_token('A')}"}).status_code == 401


def test_pin_lockout_and_fail_closed(client, monkeypatch):
    for _ in range(5):
        assert client.post("/api/v1/admin/login", json={"pin": "000000", "name": "AB"}).status_code == 401
    assert client.post("/api/v1/admin/login", json={"pin": "482913", "name": "AB"}).status_code == 429
    main.login_failures.hits.clear()
    for pin in ("", "1234"):
        monkeypatch.setattr(settings, "ADMIN_PIN", pin)
        assert client.post("/api/v1/admin/login", json={"pin": pin or "x", "name": "AB"}).status_code == 503


# ---- approval
def test_approve_twice_is_refused(client, reads, auth):
    s, _ = confirmed(client)
    url = f"/api/v1/orders/{s['order_id']}/approve"
    first = client.patch(url, json={"dietitian_notes": "ok"}, headers=auth)
    assert first.status_code == 200 and first.json()["order"]["approved_by"] == "Test Dietitian"
    assert first.json()["prep_sheet"]["patients"] == 0 and first.json()["prep_sheet"]["awaiting_payment"] == 1
    assert client.patch(url, json={}, headers=auth).status_code == 409


def test_manual_review_needs_plan_and_note(client, reads, auth):
    reads(primary_condition="other")
    s, _ = confirmed(client)
    url = f"/api/v1/orders/{s['order_id']}/approve"
    assert client.patch(url, json={}, headers=auth).status_code == 422
    plan = client.get(f"/api/v1/orders/{s['order_id']}/template?protocol=typhoid", headers=auth).json()
    assert client.patch(url, json={"plan": plan}, headers=auth).status_code == 422
    assert client.patch(url, json={"plan": plan, "dietitian_notes": "Reviewed", "amount": 2500}, headers=auth).status_code == 200


def test_template_carries_the_patients_rules(client, reads, auth):
    reads(primary_condition="other", comorbidities=["diabetes"], medications=[med("Cifran", "fluoroquinolone")])
    s, _ = confirmed(client, data={"allergies": "curd"})
    url = f"/api/v1/orders/{s['order_id']}/template"
    plan = client.get(f"{url}?protocol=typhoid&stage=stage_2", headers=auth).text.lower()
    assert "tofu" in plan
    for bad in ("paneer", "banana", "potato", "curd", "buttermilk", "ghee", " milk"):
        assert bad not in plan, bad
    assert client.get(f"{url}?protocol=typhoid&stage=steady", headers=auth).status_code == 422
    assert client.get(f"{url}?protocol=nope", headers=auth).status_code == 404


def test_template_for_an_order_saved_before_tags(client, reads, auth):
    reads(comorbidities=["diabetes"])
    s, _ = confirmed(client)
    with SessionLocal() as db:
        row = db.get(Order, s["order_id"])
        old = {k: v for k, v in row.draft.items() if k not in ("forbidden_tags", "protocol_code", "danger_signs")}
        row.draft = old
        row.extraction = {k: v for k, v in row.extraction.items() if k not in ("age_band", "diagnosis_as_written")}
        db.commit()
    assert client.get("/api/v1/orders", headers=auth).json()[0]["extraction"]["age_band"] == "unknown"
    plan = client.get(f"/api/v1/orders/{s['order_id']}/template?protocol=typhoid", headers=auth).text
    assert "banana" not in plan
    assert client.patch(f"/api/v1/orders/{s['order_id']}/approve", json={}, headers=auth).status_code == 200


# ---- sign-off
def test_sign_off_turns_a_protocol_on_and_an_edit_turns_it_off(client, reads, auth, monkeypatch):
    reads(primary_condition="dengue")
    first = scan(client).json()["draft"]
    assert first["status"] == "MANUAL_REVIEW_REQUIRED" and len(first["plan"]) == 7
    assert "not been signed off" in first["manual_review_reasons"][0]

    url = "/api/v1/admin/protocols/dengue/sign-off"
    assert client.post(url, json={"registration_no": "RD-1", "confirmed": False}, headers=auth).status_code == 422
    assert client.post(url, json={"registration_no": "  ", "confirmed": True}, headers=auth).status_code == 422
    assert client.post(url, json={"registration_no": "RD-123", "confirmed": True}).status_code == 401
    assert client.post(url, json={"registration_no": "RD-123", "confirmed": True}, headers=auth).status_code == 201
    assert scan(client).json()["draft"]["status"] == "PENDING_DIETITIAN_APPROVAL"
    state = {p["code"]: p for p in client.get("/api/v1/admin/protocols", headers=auth).json()}
    assert state["dengue"]["active"] and state["dengue"]["registration_no"] == "RD-123"
    assert state["typhoid"]["active"] and not state["malaria"]["active"]

    changed = main.PROTOCOLS["dengue"]
    monkeypatch.setitem(main.PROTOCOLS, "dengue", type(changed)(**{**changed.__dict__, "forbid": changed.forbid | {"rice"}}))
    state = {p["code"]: p for p in client.get("/api/v1/admin/protocols", headers=auth).json()}
    assert not state["dengue"]["active"] and state["dengue"]["changed_since_sign_off"]


def test_public_protocol_list_has_no_sign_off_details(client):
    r = client.get("/api/v1/protocols")
    assert r.status_code == 200 and len(r.json()) == len(main.PROTOCOLS)
    assert "registration_no" not in r.text


def test_red_list_follows_the_condition(client, reads, auth):
    reads(primary_condition="jaundice")
    s, _ = confirmed(client)
    plan = s["draft"]["plan"]
    plan[0]["evening"] = ["Soft rice with ghee"]
    url = f"/api/v1/orders/{s['order_id']}/approve"
    r = client.patch(url, json={"plan": plan, "dietitian_notes": "x"}, headers=auth)
    assert r.status_code == 422 and r.json()["detail"]["code"] == "RED_LIST"


def test_auto_plan_is_set_from_the_document(client, reads, auth):
    for cond, package in (("jaundice", "digestive"), ("diabetes", "long_term"), ("fracture", "post_surgery"), ("cancer", "personal")):
        reads(primary_condition=cond)
        assert scan(client).json()["plan_code"] == package


def test_no_allergy_text_is_not_an_allergy(client, reads, auth):
    s, _ = confirmed(client, data={"allergies": "None"})
    assert client.get("/api/v1/orders", headers=auth).json()[0]["allergies"] == ""


def test_red_list_edit_needs_override_and_note(client, reads, auth):
    s, _ = confirmed(client)
    url = f"/api/v1/orders/{s['order_id']}/approve"
    plan = s["draft"]["plan"]
    plan[2]["evening"] = ["Jowar roti"]
    r = client.patch(url, json={"plan": plan}, headers=auth)
    assert r.status_code == 422 and r.json()["detail"]["code"] == "RED_LIST"
    assert client.patch(url, json={"plan": plan, "override_red_list": True}, headers=auth).status_code == 422
    r = client.patch(
        url, json={"plan": plan, "override_red_list": True, "dietitian_notes": "Day 3 only"}, headers=auth
    )
    assert r.status_code == 200
    assert r.json()["order"]["draft"]["plan"][2]["evening"] != ["Jowar roti"]  # rules' draft kept for audit


@pytest.mark.parametrize("bad", ["short", "order", "empty"])
def test_malformed_plans(client, reads, auth, bad):
    s, _ = confirmed(client)
    plan = s["draft"]["plan"]
    if bad == "short":
        plan = plan[:6]
    elif bad == "order":
        plan = plan[::-1]
    else:
        plan[0]["morning"] = ["  "]
    assert client.patch(f"/api/v1/orders/{s['order_id']}/approve", json={"plan": plan}, headers=auth).status_code == 422


def test_start_date_cannot_be_before_the_lock(client, reads, auth):
    s, _ = confirmed(client)
    r = client.patch(
        f"/api/v1/orders/{s['order_id']}/approve", json={"start_date": kitchen.today_ist().isoformat()}, headers=auth
    )
    assert r.status_code == 422


# ---- kitchen
@pytest.mark.parametrize("hour,days", [(0, 1), (19, 1), (20, 2), (23, 2)])
def test_8pm_lock(hour, days):
    now = dt.datetime(2026, 11, 24, hour, 30, tzinfo=kitchen.IST)
    assert kitchen.first_delivery_date(now) == dt.date(2026, 11, 24) + dt.timedelta(days=days)


def test_prep_sheet_totals(client, reads, auth):
    combos = [(["diabetes"], ""), (["diabetes", "hypertension"], "peanut"), ([], "")]
    for com, allergy in combos:
        reads(comorbidities=com, fever_status="active_high")
        s, _ = confirmed(client, data={"allergies": allergy})
        client.patch(f"/api/v1/orders/{s['order_id']}/approve", json={}, headers=auth)
        assert client.post(f"/api/v1/orders/{s['order_id']}/payment", json={"action": "confirm"}, headers=auth).status_code == 200
    start = client.get("/api/v1/kitchen/dates", headers=auth).json()["next_start"]
    sheet = client.get(f"/api/v1/kitchen/prep-sheet?date={start}", headers=auth).json()
    assert sheet["patients"] == 3
    assert "2x Diabetic Swap" in sheet["modifier_summary"] and "1x Low-Sodium" in sheet["modifier_summary"]
    assert "1x Allergy" in sheet["modifier_summary"]
    by = {d["dish"]: d["portions"] for d in sheet["evening"]}
    assert by["Thin ganji (rice water)"] == 1 and by["Thin strained daliya (broken wheat)"] == 2
    day0 = dt.date.fromisoformat(start)
    for offset, n in ((-1, 0), (6, 3), (7, 0)):
        d = (day0 + dt.timedelta(days=offset)).isoformat()
        assert client.get(f"/api/v1/kitchen/prep-sheet?date={d}", headers=auth).json()["patients"] == n


# ---- clinics, limits, CORS
def test_tasting_box(client, auth):
    body = dict(clinic_name="City Clinic", contact_name="Dr A", phone="9876543210", city="Yadgir")
    assert client.post("/api/v1/tasting-box", json=body).status_code == 201
    assert client.get("/api/v1/tasting-box", headers=auth).json()[0]["phone"] == "+919876543210"
    assert client.post("/api/v1/tasting-box", json={**body, "phone": "1"}).status_code == 422


def test_scan_rate_limit(client, reads):
    codes = [scan(client).status_code for _ in range(21)]
    assert codes[:20] == [201] * 20 and codes[20] == 429


def test_cors(client):
    ok = client.get("/api/v1/health", headers={"Origin": "http://localhost:3000"})
    assert ok.headers["access-control-allow-origin"] == "http://localhost:3000"
    bad = client.get("/api/v1/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in bad.headers
