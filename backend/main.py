"""DocDabba API. Run:  uvicorn main:app --reload --port 8000"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import hmac
import json
import logging
import secrets
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Annotated, Optional
from urllib.parse import quote

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.formparsers import MultiPartParser
from starlette.responses import JSONResponse

import choices
import cooking
import extras as extra_rules
import fulfilment
import notify
import privacy
import settings
import taste
import vision
from dishes import DISHES, NO_ALLERGY, allergen_tags
from database import Billing, CookingHelp, CookingVideo, DataRequest, FamilyRecipe, Erasure, Message, Order, OrderOptions, TasteOrder, ProtocolSignOff, SessionLocal, TastingBox, create_tables, get_db, iso, utcnow
from kitchen import build_prep_sheet, first_delivery_date, today_ist
from protocols import PACKAGES, PERSONAL, PROTOCOLS, Protocol
from drugs import known_classes
from rule_engine import CannotSubstitute, build_diet_draft, build_plan, red_list_violations
from schemas import (
    ApproveRequest,
    ApproveResult,
    BillingOut,
    CancelOut,
    CancelRequest,
    ChoiceOut,
    ChoicesAction,
    ChooseRequest,
    ClaimRequest,
    ConditionRequest,
    ConfirmRequest,
    ConfirmResult,
    CookingHelpOut,
    CookingVideoIn,
    CookingVideoOut,
    CookingHelpRequest,
    DataRequestIn,
    DataRequestOut,
    DayPlan,
    DayRequest,
    DeliveryMark,
    DeliverySheet,
    DeliveryStop,
    DietDraft,
    AddressRequest,
    EraseRequest,
    ExtraOut,
    ExtraRequest,
    FamilyRecipeIn,
    FamilyRecipeOut,
    FamilyRecipeReview,
    ErasureOut,
    LoginRequest,
    LoginResult,
    ManualOrder,
    Medication,
    MenuDay,
    MessageAction,
    MessageOut,
    MessagesOut,
    OrderOut,
    PaymentAction,
    PlanCode,
    PrepSheet,
    PrescriptionExtraction,
    PrivacyOut,
    ProtocolOut,
    ProtocolState,
    RefundRequest,
    ReviewRequest,
    ScanResult,
    ServiceDay,
    SignOffRequest,
    Stage,
    TastingBoxOut,
    TasteBooked,
    ItemInfo,
    ItemRequest,
    TasteCancel,
    TasteStatus,
    TasteInfo,
    TasteMove,
    TasteOut,
    TasteRequest,
    TastingBoxRequest,
    TrackLogin,
    TrackOut,
    TrackRequest,
    UpiOut,
    normalise_indian_mobile,
)

log = logging.getLogger("docdabba")

# Uploads above this size would otherwise spill, unencrypted, into a temp file on disk. Keep every one in memory.
MultiPartParser.spool_max_size = settings.MAX_BODY_BYTES + 1

CONSENT_TEXT = (
    "I consent to DocDabba temporarily scanning this document solely to match a dietitian-reviewed recovery meal "
    "plan. Raw images are auto-deleted after review."
)
OPEN_STATUSES = ("PENDING_DIETITIAN_APPROVAL", "MANUAL_REVIEW_REQUIRED")


def purge_unconfirmed(db: Session) -> None:
    cutoff = utcnow() - dt.timedelta(hours=settings.DRAFT_RETENTION_HOURS)
    db.execute(delete(Order).where(Order.status == "SCANNED", Order.created_at < cutoff))
    db.commit()


_last_retention: Optional[dt.date] = None


def retention_once_a_day(db: Session) -> None:
    global _last_retention
    if _last_retention == today_ist():
        return
    _last_retention = today_ist()
    try:
        count = privacy.apply_retention(db)
        if count:
            log.info("retention: %d old record(s) erased", count)
    except Exception as exc:  # never stop the site over housekeeping
        db.rollback()
        log.error("retention failed: %s", type(exc).__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    create_tables()
    with SessionLocal() as db:
        purge_unconfirmed(db)
        retention_once_a_day(db)
    notify.start()
    if not settings.OPENAI_API_KEY:
        log.warning("OPENAI_API_KEY is not set: prescription scanning will answer 503.")
    if not fulfilment.upi_ready():
        log.warning("UPI_ID is missing or not valid: customers see no UPI payment option.")
    if settings.STAFF_ACCOUNTS:
        log.info("Staff accounts: %d. ADMIN_PIN is not used.", len(settings.STAFF_ACCOUNTS))
    elif len(settings.ADMIN_PIN) < settings.MIN_PIN_LENGTH:
        log.warning("ADMIN_PIN is missing or shorter than %d: the dashboard is locked.", settings.MIN_PIN_LENGTH)
    else:
        log.warning("Everyone shares ADMIN_PIN and can approve plans. Set STAFF_ACCOUNTS before more people sign in.")
    yield
    notify.stop()


app = FastAPI(title="DocDabba API", version="1.0.0", lifespan=lifespan)


@app.middleware("http")
async def limit_body(request: Request, call_next):
    if request.method in ("POST", "PUT", "PATCH"):
        length = request.headers.get("content-length")
        if length is None or not length.isdigit():
            return JSONResponse({"detail": "Content-Length is required."}, status_code=411)
        if int(length) > settings.MAX_BODY_BYTES:
            return JSONResponse({"detail": "The files are too large together. Send fewer pages."}, status_code=413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


# Added last so it wraps everything above: error answers carry CORS headers too.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

Db = Annotated[Session, Depends(get_db)]


# --------------------------------------------------------------------------- rate limits (one process)
class RateLimit:
    def __init__(self, limit: int, seconds: int) -> None:
        self.limit, self.seconds = limit, seconds
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def _recent(self, key: str) -> deque[float]:
        hits, now = self.hits[key], time.monotonic()
        while hits and now - hits[0] > self.seconds:
            hits.popleft()
        return hits

    def blocked(self, key: str) -> bool:
        return len(self._recent(key)) >= self.limit

    def add(self, key: str) -> None:
        self._recent(key).append(time.monotonic())

    def check(self, key: str) -> None:
        if self.blocked(key):
            raise HTTPException(429, "Too many requests. Please try again later.")
        self.add(key)


scan_limit = RateLimit(20, 60 * 60)
# Each public form has its own limit, so one busy hospital Wi-Fi cannot block another form.
form_limits: dict[str, RateLimit] = defaultdict(lambda: RateLimit(10, 60 * 60))
login_failures = RateLimit(5, 15 * 60)
track_failures = RateLimit(10, 15 * 60)  # per connection
track_reference_failures = RateLimit(10, 60 * 60)  # per booking, so a phone number cannot be guessed from many connections


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


# --------------------------------------------------------------------------- admin session
def _sign(payload: bytes) -> str:
    return hmac.new(settings.ADMIN_SESSION_SECRET.encode(), payload, hashlib.sha256).hexdigest()


def make_token(name: str, role: str = "admin") -> str:
    payload = base64.urlsafe_b64encode(
        json.dumps({"name": name, "role": role, "exp": int(time.time()) + settings.ADMIN_SESSION_SECONDS}).encode()
    )
    return f"{payload.decode()}.{_sign(payload)}"


def staff_session(authorization: str) -> tuple[str, str]:
    """(name, role) of the signed-in staff member. "admin" is the shared ADMIN_PIN, used only while no accounts are set."""
    denied = HTTPException(401, "Please sign in again.")
    scheme, _, token = authorization.partition(" ")
    payload, _, signature = token.partition(".")
    if scheme.lower() != "bearer" or not hmac.compare_digest(
        _sign(payload.encode()).encode(), signature.encode()
    ):
        raise denied
    data = json.loads(base64.urlsafe_b64decode(payload))
    role = data.get("role", "admin")
    if data["exp"] < time.time():
        raise denied
    if settings.STAFF_ACCOUNTS:
        account = settings.STAFF_ACCOUNTS.get(data["name"].casefold())
        if account is None or account["role"] != role:  # removed or changed since this sign-in
            raise denied
    elif role != "admin":
        raise denied
    return data["name"], role


def staff_with(*roles: str):  # noqa: ANN201
    allowed = {"admin", *roles}

    def check(authorization: Annotated[str, Header()] = "") -> str:
        name, role = staff_session(authorization)
        if role not in allowed:
            raise HTTPException(403, "Your account cannot do this. Ask the person who runs DocDabba.")
        return name

    return check


def require_registered_dietitian(authorization: Annotated[str, Header()] = "") -> str:
    """Only a dietitian account (or the shared pilot PIN) may approve food. The record names the registration number."""
    name = staff_with("dietitian")(authorization)
    account = settings.STAFF_ACCOUNTS.get(name.casefold())
    if account and account["registration_no"]:
        return f"{name} (Reg. {account['registration_no']})"[:80]
    return name


# Who may do what. The shared ADMIN_PIN ("admin") may do everything, for the pilot only.
Dietitian = Annotated[str, Depends(staff_with("dietitian", "ops"))]  # office work: orders, payments, messages, privacy
RegisteredDietitian = Annotated[str, Depends(require_registered_dietitian)]  # approving plans, protocols and recipes
Kitchen = Annotated[str, Depends(staff_with("dietitian", "ops", "kitchen"))]
Rider = Annotated[str, Depends(staff_with("dietitian", "ops", "rider"))]


def make_family_token(order_id: str) -> str:
    payload = base64.urlsafe_b64encode(
        json.dumps({"order": order_id, "exp": int(time.time()) + settings.FAMILY_SESSION_SECONDS}).encode()
    )
    return f"{payload.decode()}.{_sign(b'family.' + payload)}"


def require_family(db: Db, authorization: Annotated[str, Header()] = "") -> fulfilment.Extras:
    """The one order this family signed in to. A family token never opens the dashboard, and the other way round."""
    denied = HTTPException(401, "Please enter your booking reference again.")
    scheme, _, token = authorization.partition(" ")
    payload, _, signature = token.partition(".")
    if scheme.lower() != "bearer" or not hmac.compare_digest(
        _sign(b"family." + payload.encode()).encode(), signature.encode()
    ):
        raise denied
    data = json.loads(base64.urlsafe_b64decode(payload))
    order = db.get(Order, data["order"]) if data["exp"] >= time.time() else None
    if order is None or order.status == "SCANNED":
        raise denied
    return fulfilment.one(db, order)


Family = Annotated[fulfilment.Extras, Depends(require_family)]


@app.post("/api/v1/admin/login", response_model=LoginResult)
def login(body: LoginRequest, request: Request) -> LoginResult:
    accounts = settings.STAFF_ACCOUNTS
    if not accounts and len(settings.ADMIN_PIN) < settings.MIN_PIN_LENGTH:
        raise HTTPException(503, "The dashboard is locked. Set ADMIN_PIN (6 or more digits) in backend/.env.")
    ip = client_ip(request)
    if login_failures.blocked(ip):
        raise HTTPException(429, "Too many wrong PINs. Try again in 15 minutes.")
    name = body.name.strip()
    if accounts:
        account = accounts.get(name.casefold())
        # Compare against a dummy PIN for unknown names too, so timing does not show which names exist.
        ok = hmac.compare_digest(body.pin.encode(), (account["pin"] if account else "\0" * 8).encode()) and account is not None
        if not ok:
            login_failures.add(ip)
            raise HTTPException(401, "Wrong name or PIN.")
        name, role = account["name"], account["role"]
    else:
        if not hmac.compare_digest(body.pin.encode(), settings.ADMIN_PIN.encode()):
            login_failures.add(ip)
            raise HTTPException(401, "Wrong PIN.")
        role = "admin"
    return LoginResult(token=make_token(name, role), name=name, role=role, expires_in=settings.ADMIN_SESSION_SECONDS)


# --------------------------------------------------------------------------- helpers
def billing_out(db: Session, x: fulfilment.Extras) -> Optional[BillingOut]:
    b = x.billing
    if b is None:
        return None
    same = []
    if b.utr:
        same = list(db.scalars(select(Order.reference).join(Billing, Billing.order_id == Order.id).where(Billing.utr == b.utr, Billing.order_id != x.order.id)))
    return BillingOut(
        amount=b.amount, state=b.state, utr=b.utr, utr_used_on=same, method=b.method, claimed_at=iso(b.claimed_at), confirmed_by=b.confirmed_by,
        confirmed_at=iso(b.confirmed_at), note=b.note, refund_due=fulfilment.refund_due(x), refund_amount=b.refund_amount, refund_ref=b.refund_ref,
        refunded_by=b.refunded_by,
    )


def customer_whatsapp(x: fulfilment.Extras) -> str:
    """A ready message for staff to send. No illness, medicine or food in it."""
    order, b = x.order, x.billing
    state, link = fulfilment.state(x), f"{settings.SITE_URL}/track"
    texts = {
        "REVIEW": f"Your DocDabba booking {order.reference} is with our dietitian.",
        "PAY": f"Your DocDabba plan {order.reference} is approved. Amount: Rs {b.amount if b else 0}. Please pay and follow your order at {link}",
        "CHECKING": f"We are checking your payment for DocDabba booking {order.reference}.",
        "CANCELLED": f"Your DocDabba booking {order.reference} is cancelled.",
    }
    text = texts.get(state, f"Follow your DocDabba order {order.reference} at {link}")
    return f"https://wa.me/{order.phone.lstrip('+')}?text={quote(text)}"


def order_out(db: Session, x: fulfilment.Extras) -> OrderOut:
    order, c = x.order, x.cancellation
    return OrderOut(
        id=order.id,
        reference=order.reference,
        status=order.status,
        created_at=iso(order.created_at),
        confirmed_at=iso(order.confirmed_at),
        approved_at=iso(order.approved_at),
        approved_by=order.approved_by,
        patient_name=order.patient_name,
        phone=order.phone,
        address=order.address,
        allergies=order.allergies,
        plan_code=order.plan_code,
        # Orders saved before all conditions were supported have no age or written diagnosis.
        extraction={"diagnosis_as_written": None, "age_band": "unknown", **order.extraction},
        draft=order.draft,
        approved_plan=order.approved_plan,
        dietitian_notes=order.dietitian_notes,
        start_date=order.start_date,
        referred_by=order.extraction.get("referred_by", ""),
        state=fulfilment.state(x),
        listed_price=fulfilment.listed_price(order),
        billing=billing_out(db, x),
        cancellation=CancelOut(from_date=c.from_date, by=c.by, reason=c.reason, at=iso(c.at)) if c else None,
        days=[ServiceDay(**r) for r in fulfilment.service_rows(x)],
        warnings=fulfilment.warnings(x),
        customer_whatsapp_url=customer_whatsapp(x),
        swaps_allowed=bool(x.options and x.options.swaps_allowed),
        choices=[
            ChoiceOut(day=c.day, box=c.box, original=order.approved_plan[c.day - 1][c.box][c.position], chosen=c.chosen or "Left out", by=c.by)
            for c in sorted(x.choices, key=lambda c: (c.day, c.box != "morning", c.position))
        ],
        extras=[ExtraOut(day=e.day, box=e.box, kind=e.kind, item=e.item, price=e.price) for e in x.extras],
        erase_blocked=privacy.why_not_yet(x),
    )


def menu_days(x: fulfilment.Extras) -> list[MenuDay]:
    by_day = fulfilment.dates_by_day(x)
    open_days, caregiver = fulfilment.can_choose(x), fulfilment.can_add_caregiver(x)
    lock = first_delivery_date()
    out = []
    for r in choices.menu_rows(x.order, x.options, x.choices, by_day, open_days):
        date = r["date"]
        unlocked = date is None or date >= lock
        offers = extra_rules.offers(x.order, x.options, x.choices, r["day"], unlocked and (open_days or caregiver))
        if not open_days:
            offers = [o for o in offers if o["kind"] == "caregiver_meal"]
        address = next((a.address for a in x.addresses if a.date == date), None) if date else None
        mine = [ExtraOut(day=e.day, box=e.box, kind=e.kind, item=e.item, price=e.price) for e in x.extras if e.day == r["day"]]
        out.append(MenuDay(**r, extras=mine, extra_offers=offers, address=address))
    return out


def track_out(db: Session, x: fulfilment.Extras) -> TrackOut:
    order, b, state = x.order, x.billing, fulfilment.state(x)
    upi = None
    if state == "PAY" and b and b.amount > 0 and fulfilment.upi_ready():
        link = fulfilment.upi_link(b.amount, order.reference)
        upi = UpiOut(link=link, qr=fulfilment.upi_qr(link), upi_id=settings.UPI_ID, name=settings.UPI_NAME)
    cooked = state in ("SCHEDULED", "ACTIVE", "DONE", "CANCELLED") and x.paid
    return TrackOut(
        reference=order.reference,
        first_name=order.patient_name.split()[0],
        plan_name=PACKAGES[order.plan_code][0],
        state=state,
        amount=b.amount if b and b.amount > 0 else None,
        paid=x.paid,
        upi=upi,
        payment_note=b.note if b else "",
        days=[ServiceDay(**r) for r in fulfilment.service_rows(x)] if cooked else [],
        skips_left=max(0, fulfilment.MAX_SKIPS - len(x.skips)) if state in ("SCHEDULED", "ACTIVE") else 0,
        can_cancel=state in ("REVIEW", "PAY", "CHECKING") or (state in ("SCHEDULED", "ACTIVE") and fulfilment.refund_if_cancelled_now(x) > 0),
        cancelled_from=x.cancellation.from_date if x.cancellation else None,
        refund_if_cancelled=fulfilment.refund_if_cancelled_now(x),
        refund_due=fulfilment.refund_due(x),
        refunded=b.refund_amount if b else None,
        stickers=[t.removeprefix("Print on dabba sticker: ") for t in order.draft["sticker_alerts"]] if cooked else [],
        danger_signs=order.draft.get("danger_signs", []),
        approved_by=order.approved_by if cooked else None,
        menu=menu_days(x) if state != "REVIEW" and (x.cancellation is None or x.paid) else [],
        can_choose=fulfilment.can_choose(x),
        erase_blocked=privacy.why_not_yet(x),
        open_requests=list(db.scalars(select(DataRequest.kind).where(DataRequest.order_id == order.id, DataRequest.done_at.is_(None)))),
    )


def protocol_out(p: Protocol) -> dict:
    start = p.stages[0].code
    return {
        "code": p.code,
        "name": p.name,
        "package": p.package,
        "summary": p.summary,
        "from_playbook": p.pre_approved,
        "stages": [
            {
                "code": s.code,
                "label": s.label,
                "purpose": s.purpose,
                "days": [n for n, c in enumerate(p.calendar[start], start=1) if c == s.code],
                "menus": [
                    {"morning": [DISHES[i].name for i in a], "evening": [DISHES[i].name for i in b]} for a, b in s.menus
                ],
            }
            for s in p.stages
        ],
        "avoid": [{"title": a.title, "why": a.why} for a in p.avoid],
        "danger": p.danger,
    }


def latest_sign_offs(db: Session) -> dict[str, ProtocolSignOff]:
    return {r.code: r for r in db.scalars(select(ProtocolSignOff).order_by(ProtocolSignOff.id))}


def signed_off_codes(db: Session) -> set[str]:
    """Only sign-offs of the protocol exactly as it is now."""
    return {
        code for code, row in latest_sign_offs(db).items()
        if code in PROTOCOLS and row.fingerprint == PROTOCOLS[code].fingerprint()
    }


def package_for(draft: DietDraft) -> PlanCode:
    return PROTOCOLS[draft.protocol_code].package if draft.protocol_code else "personal"


def new_reference(db: Session) -> str:
    alphabet = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"  # no 0/O, 1/I/L: read aloud on the phone
    while True:
        ref = "DD-" + "".join(secrets.choice(alphabet) for _ in range(6))
        used = db.scalar(select(Order.id).where(Order.reference == ref)) or db.scalar(select(Erasure.id).where(Erasure.reference == ref))
        if used is None:
            return ref


def whatsapp_url(order: Order) -> Optional[str]:
    """Name, plan and reference only. Medical details stay out of the link."""
    if not settings.WHATSAPP_NUMBER:
        return None
    text = (
        f"Hello DocDabba, I would like to book {PACKAGES[order.plan_code][0]} (7 days) for {order.patient_name}. "
        f"My booking reference is {order.reference}."
    )
    return f"https://wa.me/{settings.WHATSAPP_NUMBER}?text={quote(text)}"


def _required(value: str, label: str, low: int, high: int) -> str:
    value = " ".join(value.split())
    if not low <= len(value) <= high:
        raise HTTPException(422, f"{label} must be {low} to {high} characters.")
    return value


# --------------------------------------------------------------------------- public API
@app.get("/api/v1/health")
def health() -> dict[str, bool]:
    return {"ok": True}


@app.post("/api/v1/scan-prescription", response_model=ScanResult, status_code=201)
def scan_prescription(
    request: Request,
    db: Db,
    consent_granted: Annotated[bool, Form()],
    patient_name: Annotated[str, Form()],
    phone: Annotated[str, Form()],
    address: Annotated[str, Form()],
    file: Annotated[list[UploadFile], File()],  # the pages of one document, in order
    plan_code: Annotated[PlanCode, Form()] = "auto",
    allergies: Annotated[str, Form()] = "",
) -> ScanResult:
    if not consent_granted:
        raise HTTPException(400, "Consent is required before a document can be scanned.")
    patient_name = _required(patient_name, "Patient name", 2, 80)
    address = _required(address, "Delivery address", 8, 400)
    allergies = _required(allergies, "Allergies", 0, 300)
    if NO_ALLERGY.fullmatch(allergies):
        allergies = ""
    try:
        phone = normalise_indian_mobile(phone)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    if len(file) > vision.MAX_PAGES:
        raise HTTPException(422, f"Send up to {vision.MAX_PAGES} pages at a time.")
    scan_limit.check(client_ip(request))
    consent_at = utcnow()

    try:
        extraction = vision.read_document([f.file.read(settings.MAX_IMAGE_BYTES + 1) for f in file])
    except vision.BadImage as exc:
        raise HTTPException(422, str(exc)) from None
    except vision.ReaderNotConfigured:
        raise HTTPException(503, "Scanning is not set up yet. Add OPENAI_API_KEY to backend/.env.") from None
    except vision.ReaderBusy:
        raise HTTPException(503, "The reading service is busy or out of credit. Please try again in a few minutes.") from None
    except vision.ReaderUnavailable:
        raise HTTPException(502, "We could not reach the reading service. Check your connection and try again.") from None
    finally:
        for f in file:
            f.file.close()

    draft = build_diet_draft(extraction, plan_code, allergies, signed_off_codes(db))
    if plan_code == "auto":
        plan_code = package_for(draft)

    token = secrets.token_urlsafe(32)
    order = Order(
        reference=new_reference(db),
        status="SCANNED",
        confirm_token_hash=hashlib.sha256(token.encode()).hexdigest(),
        patient_name=patient_name,
        phone=phone,
        address=address,
        allergies=allergies,
        plan_code=plan_code,
        consent_text=CONSENT_TEXT,
        consent_at=consent_at,
        extraction=extraction.model_dump(),
        draft=draft.model_dump(),
    )
    db.add(order)
    db.commit()
    purge_unconfirmed(db)
    return ScanResult(
        order_id=order.id,
        reference=order.reference,
        confirm_token=token,
        plan_code=plan_code,
        extraction=extraction,
        draft=draft,
    )


def tell(db: Session, order: Order, event: str, *values: object, detail: str = "") -> None:
    notify.queue(db, event, order.phone, [notify.first_name(order.patient_name), *map(str, values)], order_id=order.id, detail=detail)


def tell_cancelled(db: Session, x: fulfilment.Extras) -> None:
    due = fulfilment.refund_due(x)
    if due:
        tell(db, x.order, "cancelled_refund", x.order.reference, notify.money(due))
    else:
        tell(db, x.order, "cancelled", x.order.reference)


def tell_taste(db: Session, t: TasteOrder, event: str, *values: object) -> None:
    if taste.is_items(t):
        if event == "taste_delivered":
            return  # the cooking video is their message
        event = event.replace("taste_", "item_")
    notify.queue(db, event, t.phone, [notify.first_name(t.name), t.reference, *map(str, values)], taste_id=t.id)


def own_order(db: Session, order_id: str, token: str) -> Order:
    order = db.get(Order, order_id)
    given = hashlib.sha256(token.encode()).hexdigest()
    if order is None or not hmac.compare_digest(given, order.confirm_token_hash):
        raise HTTPException(404, "This booking was not found. Please scan the document again.")
    return order


@app.post("/api/v1/orders/{order_id}/condition", response_model=ScanResult)
def state_condition(order_id: str, body: ConditionRequest, db: Db) -> ScanResult:
    """The family names the illness when the document does not. The plan is only ever a suggestion to the dietitian."""
    order = own_order(db, order_id, body.confirm_token)
    if order.status != "SCANNED":
        raise HTTPException(409, "This booking has already been sent to the dietitian.")
    if body.condition not in PROTOCOLS and body.condition not in PERSONAL and body.condition != "other":
        raise HTTPException(422, "Choose an illness from the list.")
    extraction = PrescriptionExtraction(**{**order.extraction})
    if extraction.primary_condition != "unknown":
        raise HTTPException(409, "The document already states the illness. A dietitian will check it.")
    extraction.family_condition = None if body.condition == "other" else body.condition
    chosen = order.draft.get("selected_plan", "auto")
    draft = build_diet_draft(extraction, chosen, order.allergies, signed_off_codes(db))
    if chosen == "auto":
        order.plan_code = package_for(draft)
    order.extraction, order.draft = extraction.model_dump(), draft.model_dump()
    db.commit()
    return ScanResult(
        order_id=order.id, reference=order.reference, confirm_token=body.confirm_token, plan_code=order.plan_code,
        extraction=extraction, draft=draft,
    )


@app.post("/api/v1/orders/{order_id}/confirm", response_model=ConfirmResult)
def confirm_order(order_id: str, body: ConfirmRequest, db: Db) -> ConfirmResult:
    order = own_order(db, order_id, body.confirm_token)
    if order.status == "SCANNED":  # confirming twice is harmless
        order.status = order.draft["status"]
        order.confirmed_at = utcnow()
        tell(db, order, "plan_received", order.reference)
        db.commit()
    return ConfirmResult(
        order_id=order.id, reference=order.reference, status=order.status, whatsapp_url=whatsapp_url(order)
    )


# --------------------------------------------------------------------------- orders typed in from WhatsApp (staff)
@app.post("/api/v1/orders/manual", response_model=OrderOut, status_code=201)
def manual_order(body: ManualOrder, staff: Dietitian, db: Db) -> OrderOut:
    """No photo and no AI: staff read the prescription in WhatsApp and type what it says. The same food rules apply."""
    medicines = [
        Medication(brand_or_generic=m, drug_class_guess=sorted(known_classes(m))[0] if known_classes(m) else "unknown") for m in body.medicines
    ]
    extraction = PrescriptionExtraction(
        document_type="prescription", primary_condition=body.condition, diagnosis_as_written=body.diagnosis_as_written, age_band=body.age_band,
        fever_status=body.fever_status, medications=medicines, comorbidities=body.comorbidities, lab_flags=[],
        doctor_diet_notes=body.doctor_diet_notes or None, legibility_score=1.0,
        uncertainty_notes=[f"Typed in by {staff} from a WhatsApp photo. The photo is not stored here."],
    )
    allergies = "" if NO_ALLERGY.fullmatch(body.allergies) else body.allergies
    draft = build_diet_draft(extraction, "auto", allergies, signed_off_codes(db))
    stored = extraction.model_dump() | {"referred_by": body.referred_by}
    now = utcnow()
    order = Order(
        reference=new_reference(db), status=draft.status, confirm_token_hash=hashlib.sha256(secrets.token_bytes(32)).hexdigest(),
        patient_name=body.patient_name, phone=body.phone, address=body.address, allergies=allergies, plan_code=package_for(draft),
        consent_text=f"{CONSENT_TEXT} Given on WhatsApp ({body.consent_note}); recorded by {staff}.", consent_at=now,
        extraction=stored, draft=draft.model_dump(), confirmed_at=now,
    )
    db.add(order)
    db.flush()
    tell(db, order, "plan_received", order.reference)
    db.commit()
    return order_out(db, fulfilment.one(db, order))


# --------------------------------------------------------------------------- the taste box
@app.get("/api/v1/taste", response_model=TasteInfo)
def taste_info() -> TasteInfo:
    return TasteInfo(menu=taste.menu(), price=settings.TASTE_BOX_PRICE, dates=taste.dates_open())


@app.post("/api/v1/taste", response_model=TasteBooked, status_code=201)
def taste_book(body: TasteRequest, request: Request, db: Db) -> TasteBooked:
    form_limits["taste_book"].check(client_ip(request))
    order = taste.book(db, body.name, body.phone, body.address, "" if NO_ALLERGY.fullmatch(body.allergies) else body.allergies, body.date, body.slot)
    tell_taste(db, order, "taste_requested", notify.day(order.date), taste.SLOTS[order.slot])
    notify.save(db)
    return TasteBooked(reference=order.reference, date=order.date, slot=order.slot, price=order.amount)


def taste_out(t: TasteOrder) -> TasteOut:
    return TasteOut(
        id=t.id, reference=t.reference, name=t.name, phone=t.phone, address=t.address, allergies=t.allergies, date=t.date, slot=t.slot, amount=t.amount,
        state=t.state, note=t.note, by=t.by, created_at=iso(t.created_at), items=taste.lines(t) if taste.is_items(t) else [],
    )


# --------------------------------------------------------------------------- single items, without a plan
@app.get("/api/v1/items", response_model=ItemInfo)
def item_info() -> ItemInfo:
    return ItemInfo(items=taste.item_menu(), dates=taste.dates_open(), max_quantity=taste.MAX_QUANTITY)


@app.post("/api/v1/items", response_model=TasteBooked, status_code=201)
def item_book(body: ItemRequest, request: Request, db: Db) -> TasteBooked:
    form_limits["item_book"].check(client_ip(request))
    allergies = "" if NO_ALLERGY.fullmatch(body.allergies) else body.allergies
    order = taste.book_items(db, body.name, body.phone, body.address, allergies, body.date, body.slot, body.items)
    tell_taste(db, order, "taste_requested", notify.day(order.date), taste.SLOTS[order.slot])
    notify.save(db)
    return TasteBooked(reference=order.reference, date=order.date, slot=order.slot, price=order.amount)


@app.get("/api/v1/taste/orders", response_model=list[TasteOut])
def taste_list(_: Dietitian, db: Db) -> list[TasteOut]:
    since = today_ist() - dt.timedelta(days=30)
    rows = db.scalars(select(TasteOrder).where(TasteOrder.date >= since).order_by(TasteOrder.date, TasteOrder.slot.desc(), TasteOrder.id))
    return [taste_out(t) for t in rows]


@app.post("/api/v1/taste/orders/{taste_id}", response_model=TasteOut)
def taste_move(taste_id: int, body: TasteMove, staff: Dietitian, db: Db) -> TasteOut:
    row = db.get(TasteOrder, taste_id)
    if row is None:
        raise HTTPException(404, "Taste box not found.")
    taste.move(row, body.action, body.note, staff)
    if body.action == "confirm":
        price = f"Rs {notify.money(row.amount)}" if row.amount else "as we told you on the call"
        tell_taste(db, row, "taste_confirmed", notify.day(row.date), taste.SLOTS[row.slot], price)
    elif body.action == "cancel":
        tell_taste(db, row, "taste_cancelled")
    elif body.action == "deliver":
        tell_taste(db, row, "taste_delivered", f"{settings.SITE_URL}/menu")
        db.flush()
        send_cooking_video(db, row.date, row.slot)
    db.commit()
    return taste_out(row)


# --------------------------------------------------------------------------- recipes and cooking help
def family_out(f: FamilyRecipe) -> FamilyRecipeOut:
    return FamilyRecipeOut(
        id=f.id, by=f.name.split()[0], title=f.title, ingredients=f.ingredients, method=f.method, conditions=f.conditions, note=f.review_note,
        may_contain=cooking.may_contain(f"{f.title} {f.ingredients}"),
    )


@app.get("/api/v1/family-recipes", response_model=list[FamilyRecipeOut])
def family_recipes(db: Db) -> list[FamilyRecipeOut]:
    """Only recipes a dietitian approved, newest first."""
    return [family_out(f) for f in db.scalars(select(FamilyRecipe).where(FamilyRecipe.state == "APPROVED").order_by(FamilyRecipe.id.desc()))]


@app.post("/api/v1/family-recipes", status_code=201)
def share_recipe(body: FamilyRecipeIn, request: Request, db: Db) -> dict[str, bool]:
    form_limits["share_recipe"].check(client_ip(request))
    db.add(FamilyRecipe(name=body.name, phone=body.phone, title=body.title, ingredients=body.ingredients, method=body.method, suggested_for=body.suggested_for))
    db.commit()
    return {"received": True}


@app.post("/api/v1/cooking-help", status_code=201)
def ask_cooking_help(body: CookingHelpRequest, request: Request, db: Db) -> dict[str, bool]:
    form_limits["ask_cooking_help"].check(client_ip(request))
    unknown = [d for d in body.dishes if d not in cooking.R]
    if unknown:
        raise HTTPException(422, "Choose dishes from our recipes.")
    db.add(CookingHelp(name=body.name, phone=body.phone, dishes=list(dict.fromkeys(body.dishes)), how=body.how, when=body.when, note=body.note))
    db.commit()
    return {"received": True}


@app.get("/api/v1/cooking-help/requests", response_model=list[CookingHelpOut])
def cooking_help_list(_: Kitchen, db: Db) -> list[CookingHelpOut]:
    rows = db.scalars(select(CookingHelp).order_by(CookingHelp.state, CookingHelp.id.desc()).limit(200))
    return [CookingHelpOut(id=c.id, name=c.name, phone=c.phone, dishes=c.dishes, how=c.how, when=c.when, note=c.note, state=c.state, done_by=c.done_by,
                           created_at=iso(c.created_at)) for c in rows]


@app.post("/api/v1/cooking-help/requests/{help_id}/done")
def cooking_help_done(help_id: int, staff: Kitchen, db: Db) -> dict[str, bool]:
    row = db.get(CookingHelp, help_id)
    if row is None or row.state == "DONE":
        raise HTTPException(404, "Request not found, or already done.")
    row.state, row.done_by = "DONE", staff
    db.commit()
    return {"done": True}


@app.get("/api/v1/family-recipes/review", response_model=list[FamilyRecipeReview])
def family_review_list(_: Dietitian, db: Db) -> list[FamilyRecipeReview]:
    rows = db.scalars(select(FamilyRecipe).order_by(FamilyRecipe.state != "PENDING", FamilyRecipe.id.desc()).limit(200))
    return [FamilyRecipeReview(**family_out(f).model_dump(), name=f.name, phone=f.phone, suggested_for=f.suggested_for, state=f.state,
                               claims=cooking.claims_in(f"{f.title} {f.ingredients} {f.method} {f.suggested_for}"), created_at=iso(f.created_at)) for f in rows]


@app.post("/api/v1/family-recipes/{recipe_id}", response_model=FamilyRecipeOut)
def family_review(recipe_id: int, body: ReviewRequest, staff: RegisteredDietitian, db: Db) -> FamilyRecipeOut:
    row = db.get(FamilyRecipe, recipe_id)
    if row is None:
        raise HTTPException(404, "Recipe not found.")
    if body.action == "approve":
        bad = [c for c in body.conditions if c not in PROTOCOLS]
        if bad or not body.conditions:
            raise HTTPException(422, "Choose the conditions this recipe suits.")
        found = cooking.claims_in(f"{row.title} {row.ingredients} {row.method} {body.note}")
        if found:
            raise HTTPException(422, f"Remove words that promise a cure before approving: {', '.join(found)}.")
        row.state, row.conditions, row.phone = "APPROVED", list(dict.fromkeys(body.conditions)), ""
    else:
        if not body.note:
            raise HTTPException(422, "Say why, for your records.")
        row.state = "REJECTED"
    row.review_note, row.reviewed_by = body.note, staff
    db.commit()
    return family_out(row)


@app.post("/api/v1/tasting-box", status_code=201)
def request_tasting_box(body: TastingBoxRequest, request: Request, db: Db) -> dict[str, bool]:
    form_limits["request_tasting_box"].check(client_ip(request))
    db.add(TastingBox(**body.model_dump()))
    db.commit()
    return {"received": True}


# --------------------------------------------------------------------------- dietitian API
@app.get("/api/v1/orders", response_model=list[OrderOut])
def list_orders(_: Dietitian, db: Db) -> list[OrderOut]:
    retention_once_a_day(db)
    rows = db.scalars(select(Order).where(Order.status != "SCANNED").order_by(Order.confirmed_at.desc())).all()
    extras = fulfilment.load(db, rows)
    for x in extras.values():
        fulfilment.ensure_billing(db, x)
    db.commit()
    return [order_out(db, extras[o.id]) for o in rows]


@app.get("/api/v1/protocols", response_model=list[ProtocolOut])
def list_protocols() -> list[dict]:
    return [protocol_out(p) for p in PROTOCOLS.values()]


@app.get("/api/v1/admin/protocols", response_model=list[ProtocolState])
def protocol_register(_: Dietitian, db: Db) -> list[dict]:
    rows, current = latest_sign_offs(db), signed_off_codes(db)
    out = []
    for p in PROTOCOLS.values():
        row = rows.get(p.code)
        out.append({
            **protocol_out(p),
            "active": p.pre_approved or p.code in current,
            "signed_by": row.signed_by if row else None,
            "registration_no": row.registration_no if row else None,
            "signed_at": iso(row.signed_at) if row else None,
            "changed_since_sign_off": row is not None and p.code not in current,
        })
    return out


@app.post("/api/v1/admin/protocols/{code}/sign-off", status_code=201)
def sign_off(code: str, body: SignOffRequest, dietitian: RegisteredDietitian, db: Db) -> dict[str, bool]:
    protocol = PROTOCOLS.get(code)
    if protocol is None:
        raise HTTPException(404, "Protocol not found.")
    if not body.confirmed:
        raise HTTPException(422, "Confirm that you have reviewed every stage.")
    db.add(ProtocolSignOff(
        code=code, fingerprint=protocol.fingerprint(), signed_by=dietitian, registration_no=body.registration_no
    ))
    db.commit()
    return {"signed": True}


@app.get("/api/v1/orders/{order_id}/template", response_model=list[DayPlan])
def plan_template(order_id: str, protocol: str, _: RegisteredDietitian, db: Db, stage: Optional[Stage] = None) -> list[DayPlan]:
    """A starting point for a manual-review order, with this patient's comorbidity, medicine and allergy rules applied."""
    order, chosen = db.get(Order, order_id), PROTOCOLS.get(protocol)
    if order is None or order.status == "SCANNED" or chosen is None:
        raise HTTPException(404, "Order or protocol not found.")
    start = stage or chosen.stages[0].code
    if start not in chosen.calendar:
        raise HTTPException(422, "This protocol has no such stage.")
    draft = order.draft
    forbid = set(draft.get("forbidden_tags", ()))
    if "forbidden_tags" not in draft:  # an order saved before tags existed
        if any(x.startswith("DIABETIC_SWAP") for x in draft["kitchen_modifiers"]):
            forbid |= {"high_gi", "sweet"}
        if draft["sticker_alerts"]:
            forbid.add("paneer")
        forbid |= allergen_tags(order.allergies)
    try:
        return build_plan(chosen, start, forbid)
    except CannotSubstitute as exc:
        raise HTTPException(422, f"No safe replacement for {exc} in this protocol. Choose another.") from None


@app.patch("/api/v1/orders/{order_id}/approve", response_model=ApproveResult)
def approve_order(order_id: str, body: ApproveRequest, dietitian: RegisteredDietitian, db: Db) -> ApproveResult:
    order = db.get(Order, order_id)
    if order is None or order.status == "SCANNED":
        raise HTTPException(404, "Order not found.")
    if order.status not in OPEN_STATUSES:
        raise HTTPException(409, "This order is already approved.")
    if fulfilment.one(db, order).cancellation is not None:
        raise HTTPException(409, "The family cancelled this order.")

    notes = body.dietitian_notes.strip()
    plan = body.plan or [DayPlan(**d) for d in order.draft["plan"]]
    if not plan:
        raise HTTPException(422, "This order has no automatic plan. Write the 7-day plan before approving.")
    if order.status == "MANUAL_REVIEW_REQUIRED" and not notes:
        raise HTTPException(422, "Add a note explaining your decision before approving a manual-review order.")
    checks = {
        order.draft.get("protocol_code"), order.extraction["primary_condition"], body.protocol_code,
        *order.extraction.get("also_conditions", ()),
    } & PROTOCOLS.keys()
    if checks:
        violations = [v for code in sorted(checks) for v in red_list_violations(plan, PROTOCOLS[code])]
        violations = list(dict.fromkeys(violations))
        if violations and not body.override_red_list:
            raise HTTPException(
                422, {"code": "RED_LIST", "message": "The plan contains Red List foods.", "violations": violations}
            )
        if violations and not notes:
            raise HTTPException(422, "Add a note explaining why a Red List food is allowed.")

    amount = body.amount or fulfilment.listed_price(order)
    if amount is None:
        raise HTTPException(422, "Enter the price for this plan. It has no listed price.")
    earliest = first_delivery_date()
    start = body.start_date or earliest
    if start < earliest:
        raise HTTPException(422, f"The earliest start is {earliest:%d %b %Y}. The next day locks at 8 PM.")

    # The status check is part of the write, so two dietitians cannot both approve.
    result = db.execute(
        update(Order)
        .where(Order.id == order_id, Order.status.in_(OPEN_STATUSES))
        .values(
            status="APPROVED",
            approved_plan=[d.model_dump() for d in plan],
            dietitian_notes=notes,
            approved_by=dietitian,
            approved_at=utcnow(),
            start_date=start,
        )
    )
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(409, "This order is already approved.")
    fulfilment.open_billing(db, order, amount)
    tell(db, order, "plan_approved", order.reference, notify.money(amount), notify.track_link())
    allow = body.allow_swaps if body.allow_swaps is not None else order.draft["status"] == "PENDING_DIETITIAN_APPROVAL"
    db.add(OrderOptions(
        order_id=order.id, protocol_code=body.protocol_code or order.draft.get("protocol_code"), swaps_allowed=allow, by=dietitian
    ))
    db.commit()
    db.refresh(order)
    return ApproveResult(order=order_out(db, fulfilment.one(db, order)), prep_sheet=build_prep_sheet(db, start))


# --------------------------------------------------------------------------- payment, days and deliveries (staff)
def staff_order(db: Session, order_id: str) -> fulfilment.Extras:
    order = db.get(Order, order_id)
    if order is None or order.status == "SCANNED":
        raise HTTPException(404, "Order not found.")
    x = fulfilment.one(db, order)
    fulfilment.ensure_billing(db, x)
    return x


def saved(db: Session, x: fulfilment.Extras) -> fulfilment.Extras:
    try:
        db.commit()
    except IntegrityError:  # the same click arrived twice
        db.rollback()
    return fulfilment.one(db, x.order)


@app.exception_handler(taste.NotPossible)
@app.exception_handler(choices.NotAChoice)
@app.exception_handler(fulfilment.NotAllowed)
def not_allowed(_request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=409)


@app.post("/api/v1/orders/{order_id}/payment", response_model=OrderOut)
def payment(order_id: str, body: PaymentAction, staff: Dietitian, db: Db) -> OrderOut:
    """Staff check the bank or the cash first. Nothing here moves money."""
    x = staff_order(db, order_id)
    if body.action == "confirm":
        fulfilment.confirm_payment(x, staff, body.method, body.reference.strip())
        days = fulfilment.days_of(x)
        if x.cancellation is None and days:
            tell(db, x.order, "payment_received", notify.money(x.billing.amount), x.order.reference, notify.day(days[0]), notify.track_link())
    elif body.action == "reject":
        if not body.note.strip():
            raise HTTPException(422, "Say why, so the family knows what to do.")
        fulfilment.reject_payment(x, body.note.strip())
        tell(db, x.order, "payment_not_received", x.order.reference, body.note.strip(), notify.track_link(), detail=utcnow().isoformat())
    else:
        if body.amount is None:
            raise HTTPException(422, "Enter the amount.")
        if x.billing is None or x.billing.state != "DUE" or x.cancellation is not None:
            raise HTTPException(409, "The amount can be changed only while payment is due.")
        x.billing.amount = body.amount
    return order_out(db, saved(db, x))


@app.post("/api/v1/orders/{order_id}/refund", response_model=OrderOut)
def refund(order_id: str, body: RefundRequest, staff: Dietitian, db: Db) -> OrderOut:
    """Records a refund that staff have already sent."""
    x = staff_order(db, order_id)
    fulfilment.record_refund(x, staff, body.reference.strip())
    tell(db, x.order, "refund_sent", notify.money(x.billing.refund_amount), x.order.reference, body.reference.strip())
    return order_out(db, saved(db, x))


@app.post("/api/v1/orders/{order_id}/cancel", response_model=OrderOut)
def staff_cancel(order_id: str, body: CancelRequest, staff: Dietitian, db: Db) -> OrderOut:
    if not body.reason.strip():
        raise HTTPException(422, "Write the reason for cancelling.")
    x = staff_order(db, order_id)
    fulfilment.cancel(db, x, staff, body.reason.strip())
    tell_cancelled(db, x)
    return order_out(db, saved(db, x))


@app.post("/api/v1/orders/{order_id}/skip", response_model=OrderOut)
def staff_skip(order_id: str, body: DayRequest, staff: Dietitian, db: Db) -> OrderOut:
    x = staff_order(db, order_id)
    fulfilment.skip(db, x, body.date, staff)
    db.flush()
    after = fulfilment.one(db, x.order)
    tell(db, x.order, "day_skipped", notify.day(body.date), x.order.reference, notify.day(fulfilment.days_of(after)[-1]), detail=body.date.isoformat())
    return order_out(db, saved(db, x))


@app.post("/api/v1/orders/{order_id}/resume", response_model=OrderOut)
def staff_resume(order_id: str, body: DayRequest, staff: Dietitian, db: Db) -> OrderOut:
    x = staff_order(db, order_id)
    fulfilment.resume(db, x, body.date)
    return order_out(db, saved(db, x))


@app.post("/api/v1/orders/{order_id}/choices", response_model=OrderOut)
def staff_choices(order_id: str, body: ChoicesAction, staff: Dietitian, db: Db) -> OrderOut:
    """The dietitian opens or closes dish choices, or puts the approved menu back."""
    x = staff_order(db, order_id)
    if x.order.status != "APPROVED":
        raise HTTPException(409, "Approve the plan first.")
    if body.allow is not None:
        if x.options is None:
            code = x.order.draft.get("protocol_code")
            db.add(OrderOptions(order_id=order_id, protocol_code=code, swaps_allowed=body.allow, by=staff))
        else:
            x.options.swaps_allowed, x.options.by = body.allow, staff
    if body.reset:
        choices.reset(db, x.order, fulfilment.dates_by_day(x))
    return order_out(db, saved(db, x))


# --------------------------------------------------------------------------- privacy (staff)
@app.post("/api/v1/orders/{order_id}/erase")
def staff_erase(order_id: str, body: EraseRequest, staff: Dietitian, db: Db) -> dict[str, bool]:
    if not body.reason.strip():
        raise HTTPException(422, "Write the reason for deleting.")
    privacy.erase(db, staff_order(db, order_id), staff, body.reason.strip())
    return {"erased": True}


@app.get("/api/v1/orders/{order_id}/export")
def staff_export(order_id: str, _: Dietitian, db: Db) -> dict:
    """For a family that asked for a copy. Staff check who is asking first."""
    x = staff_order(db, order_id)
    return privacy.export(x, x.choices)


@app.get("/api/v1/privacy", response_model=PrivacyOut)
def privacy_desk(_: Dietitian, db: Db) -> PrivacyOut:
    rows = db.execute(select(DataRequest, Order).join(Order, Order.id == DataRequest.order_id).order_by(DataRequest.id.desc())).all()
    return PrivacyOut(
        retention_days=settings.RETENTION_DAYS,
        enquiry_retention_days=settings.ENQUIRY_RETENTION_DAYS,
        requests=[
            DataRequestOut(
                id=r.id, order_id=o.id, reference=o.reference, patient_name=o.patient_name, phone=o.phone, kind=r.kind, note=r.note,
                created_at=iso(r.created_at), done_by=r.done_by, done_at=iso(r.done_at),
            ) for r, o in rows
        ],
        erasures=[
            ErasureOut(reference=e.reference, by=e.by, reason=e.reason, at=iso(e.at), amount=e.amount)
            for e in db.scalars(select(Erasure).order_by(Erasure.id.desc()).limit(200))
        ],
    )


@app.post("/api/v1/privacy/{request_id}/done")
def privacy_done(request_id: int, staff: Dietitian, db: Db) -> dict[str, bool]:
    row = db.get(DataRequest, request_id)
    if row is None or row.done_at is not None:
        raise HTTPException(404, "Request not found, or already closed.")
    row.done_by, row.done_at = staff, utcnow()
    db.commit()
    return {"done": True}


def delivery_sheet(db: Session, day: dt.date) -> DeliverySheet:
    """Only what a delivery person needs: no illness, medicine, allergy or food."""
    stops = []
    for x, number in fulfilment.on_day(db, day):
        m, e = x.deliveries.get((day, "morning")), x.deliveries.get((day, "evening"))
        stops.append(DeliveryStop(
            order_id=x.order.id, reference=x.order.reference, patient_name=x.order.patient_name, phone=x.order.phone,
            address=fulfilment.address_on(x, day), day=number,
            morning_state=m.state if m else None, evening_state=e.state if e else None, morning_note=m.note if m else "", evening_note=e.note if e else "",
            collect=fulfilment.to_collect(x, number), extras=[f"{notify.SLOTS[ex.box]}: {ex.item}" for ex in x.extras if ex.day == number],
            address_changed=fulfilment.address_on(x, day) != x.order.address,
        ))
    return DeliverySheet(date=day, stops=stops, taste=[taste_out(t) for t in taste.cooking(db, day)])


# --------------------------------------------------------------------------- cooking videos
def send_cooking_video(db: Session, day: dt.date, box: str) -> None:
    """Queue the day's video for every family whose box from this cooking was delivered. Each family gets it once."""
    video = db.scalar(select(CookingVideo).where(CookingVideo.date == day, CookingVideo.box == box))
    if video is None:
        return
    for x, _number in fulfilment.on_day(db, day):
        d = x.deliveries.get((day, box))
        if d is not None and d.state == "DELIVERED":
            tell(db, x.order, "cooking_video", notify.SLOTS[box], notify.day(day), video.url, detail=f"{day}{box}")
    for t in taste.cooking(db, day):
        if t.slot == box and t.state == "DELIVERED":
            notify.queue(db, "cooking_video", t.phone, [notify.first_name(t.name), notify.SLOTS[box], notify.day(day), video.url], taste_id=t.id,
                         detail=f"{day}{box}")


def video_out(db: Session, v: CookingVideo) -> CookingVideoOut:
    sent = db.scalars(select(Message.key).where(Message.event == "cooking_video", Message.key.like(f"%:{v.date}{v.box}"))).all()
    return CookingVideoOut(date=v.date, box=v.box, url=v.url, by=v.by, sent_to=len(sent))


@app.get("/api/v1/kitchen/videos", response_model=list[CookingVideoOut])
def cooking_videos(_: Kitchen, db: Db, date: Optional[dt.date] = None) -> list[CookingVideoOut]:
    day = date or today_ist()
    return [video_out(db, v) for v in db.scalars(select(CookingVideo).where(CookingVideo.date == day).order_by(CookingVideo.box.desc()))]


@app.post("/api/v1/kitchen/videos", response_model=CookingVideoOut)
def add_cooking_video(body: CookingVideoIn, staff: Kitchen, db: Db) -> CookingVideoOut:
    if body.date > today_ist():
        raise HTTPException(422, "Add the video on the day it was cooked.")
    if body.date < today_ist() - dt.timedelta(days=2):
        raise HTTPException(422, "This day is too old to send a video for.")
    video = db.scalar(select(CookingVideo).where(CookingVideo.date == body.date, CookingVideo.box == body.box))
    if video is None:
        video = CookingVideo(date=body.date, box=body.box, url=body.url, by=staff)
        db.add(video)
    else:  # a corrected link; families already sent the old one are not messaged again
        video.url, video.by = body.url, staff
    db.flush()
    send_cooking_video(db, body.date, body.box)
    notify.save(db)
    return video_out(db, video)


@app.get("/api/v1/deliveries", response_model=DeliverySheet)
def deliveries(_: Rider, db: Db, date: Optional[dt.date] = None) -> DeliverySheet:
    return delivery_sheet(db, date or today_ist())


@app.post("/api/v1/deliveries", response_model=DeliverySheet)
def mark_delivery(body: DeliveryMark, staff: Rider, db: Db) -> DeliverySheet:
    x = staff_order(db, body.order_id)
    if body.state == "MISSED" and not body.note.strip():
        raise HTTPException(422, "Say why the box was not delivered.")
    fulfilment.mark_delivery(db, x, body.date, body.box, body.state, body.note.strip(), staff)
    if body.state == "MISSED":
        tell(db, x.order, "box_missed", notify.SLOTS[body.box], notify.day(body.date), x.order.reference, body.note.strip(), detail=f"{body.date}{body.box}")
    days = fulfilment.days_of(x)
    if body.state == "DELIVERED" and body.box == "evening" and days and body.date == days[-1]:
        tell(db, x.order, "plan_complete", x.order.reference)
    saved(db, x)
    if body.state == "DELIVERED":
        send_cooking_video(db, body.date, body.box)
        notify.save(db)
    return delivery_sheet(db, body.date)


# --------------------------------------------------------------------------- the family's own order page
def not_found(ip: str, reference: str) -> None:
    track_failures.add(ip)
    track_reference_failures.add(reference)
    raise HTTPException(404, "We could not find that booking. Check the reference and the mobile number used to book.")


def find_taste(db: Session, reference: str, phone: str, ip: str) -> TasteOrder:
    row = db.scalar(select(TasteOrder).where(TasteOrder.reference == reference))
    known = row.phone if row else "+910000000000"
    if not hmac.compare_digest(phone.encode(), known.encode()) or row is None:
        not_found(ip, reference)
    return row


def taste_status(t: TasteOrder) -> TasteStatus:
    return TasteStatus(
        reference=t.reference, first_name=t.name.split()[0], date=t.date, slot=t.slot, state=t.state, price=t.amount,
        menu=[{"name": line, "contains": None} for line in taste.lines(t)] if taste.is_items(t) else taste.menu(),
        can_cancel=taste.can_cancel(t),
    )


@app.post("/api/v1/taste/cancel", response_model=TasteStatus)
def taste_cancel(body: TasteCancel, request: Request, db: Db) -> TasteStatus:
    ip = client_ip(request)
    if track_failures.blocked(ip) or track_reference_failures.blocked(body.reference):
        raise HTTPException(429, "Too many tries. Please wait a while and try again.")
    if not body.reference.startswith(("TB-", "IT-")):
        raise HTTPException(422, "This is not a taste box reference.")
    row = find_taste(db, body.reference, body.phone, ip)
    taste.cancel_by_family(row, body.reason.strip())
    tell_taste(db, row, "taste_cancelled")
    db.commit()
    return taste_status(row)


@app.post("/api/v1/track", response_model=TrackLogin)
def track_login(body: TrackRequest, request: Request, db: Db) -> TrackLogin:
    ip = client_ip(request)
    if track_failures.blocked(ip) or track_reference_failures.blocked(body.reference):
        raise HTTPException(429, "Too many tries. Please wait a while and try again.")
    if body.reference.startswith(("TB-", "IT-")):
        return TrackLogin(taste=taste_status(find_taste(db, body.reference, body.phone, ip)))
    order = db.scalar(select(Order).where(Order.reference == body.reference, Order.status != "SCANNED"))
    known = order.phone if order else "+910000000000"
    if not hmac.compare_digest(body.phone.encode(), known.encode()) or order is None:
        not_found(ip, body.reference)
    x = fulfilment.one(db, order)
    fulfilment.ensure_billing(db, x)
    db.commit()
    return TrackLogin(token=make_family_token(order.id), order=track_out(db, x))


@app.get("/api/v1/track", response_model=TrackOut)
def track(x: Family, db: Db) -> TrackOut:
    return track_out(db, x)


@app.post("/api/v1/track/payment", response_model=TrackOut)
def track_payment(body: ClaimRequest, x: Family, db: Db) -> TrackOut:
    fulfilment.claim(x, body.utr)
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/skip", response_model=TrackOut)
def track_skip(body: DayRequest, x: Family, db: Db) -> TrackOut:
    fulfilment.skip(db, x, body.date, "family")
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/resume", response_model=TrackOut)
def track_resume(body: DayRequest, x: Family, db: Db) -> TrackOut:
    fulfilment.resume(db, x, body.date)
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/cancel", response_model=TrackOut)
def track_cancel(body: CancelRequest, x: Family, db: Db) -> TrackOut:
    fulfilment.cancel(db, x, "family", body.reason.strip())
    tell_cancelled(db, x)
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/choose", response_model=TrackOut)
def track_choose(body: ChooseRequest, x: Family, db: Db) -> TrackOut:
    if not fulfilment.can_choose(x):
        raise choices.NotAChoice("Your dietitian has fixed this menu. Please message us to ask for a change.")
    choices.choose(
        db, x.order, x.options, x.choices, fulfilment.dates_by_day(x), body.day, body.box, body.position, body.dish, "family"
    )
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/extra", response_model=TrackOut)
def track_extra(body: ExtraRequest, x: Family, db: Db) -> TrackOut:
    if not fulfilment.can_add_caregiver(x):
        raise choices.NotAChoice("Extras can be changed only while the plan is open.")
    by_day = fulfilment.dates_by_day(x)
    if by_day and body.day not in by_day:
        raise choices.NotAChoice("That day is no longer in the plan.")
    date = by_day.get(body.day)
    if body.add:
        extra_rules.add(db, x.order, x.options, x.choices, x.extras, body.day, body.box, body.kind, date, "family")
    else:
        extra_rules.remove(db, x.extras, body.day, body.box, body.kind, date)
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/address", response_model=TrackOut)
def track_address(body: AddressRequest, x: Family, db: Db) -> TrackOut:
    if not x.paid or x.cancellation is not None or body.date not in fulfilment.days_of(x):
        raise choices.NotAChoice("Choose a delivery day of your plan.")
    extra_rules.set_address(db, x.order, x.addresses, body.date, body.address, "family")
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/request", response_model=TrackOut)
def track_request(body: DataRequestIn, x: Family, db: Db) -> TrackOut:
    """A copy or a correction. Medical details are never shown on the order page, so staff answer after checking who asks."""
    waiting = db.scalars(select(DataRequest.kind).where(DataRequest.order_id == x.order.id, DataRequest.done_at.is_(None))).all()
    if body.kind in waiting:
        raise fulfilment.NotAllowed("We already have this request. Our team will call you.")
    if body.kind == "correct" and not body.note.strip():
        raise HTTPException(422, "Tell us what is wrong.")
    db.add(DataRequest(order_id=x.order.id, kind=body.kind, note=body.note.strip()))
    return track_out(db, saved(db, x))


@app.post("/api/v1/track/erase")
def track_erase(body: EraseRequest, x: Family, db: Db) -> dict[str, bool]:
    privacy.erase(db, x, "family", "asked by the family")
    return {"erased": True}


# --------------------------------------------------------------------------- WhatsApp messages (staff)
def message_out(db: Session, m: Message) -> MessageOut:
    if m.order_id:
        o = db.get(Order, m.order_id)
        ref, name = (o.reference, o.patient_name) if o else ("", "")
    else:
        t = db.get(TasteOrder, m.taste_id) if m.taste_id else None
        ref, name = (t.reference, t.name) if t else ("", "")
    return MessageOut(
        id=m.id, event=m.event, reference=ref, name=name, phone=m.phone, body=m.body, state=m.state, channel=m.channel, error=m.error, by=m.by,
        created_at=iso(m.created_at), sent_at=iso(m.sent_at),
    )


@app.get("/api/v1/messages", response_model=MessagesOut)
def messages(_: Dietitian, db: Db) -> MessagesOut:
    waiting = db.scalars(select(Message).where(Message.state.in_(("PENDING", "FAILED"))).order_by(Message.id)).all()
    if notify.automatic():
        waiting = [m for m in waiting if m.state == "FAILED" or m.channel == "manual"]
    done = db.scalars(select(Message).where(Message.state.in_(("SENT", "SKIPPED"))).order_by(Message.id.desc()).limit(100)).all()
    return MessagesOut(automatic=notify.automatic(), waiting=len(waiting), messages=[message_out(db, m) for m in [*waiting, *done]])


@app.post("/api/v1/messages/{message_id}", response_model=MessageOut)
def message_action(message_id: int, body: MessageAction, staff: Dietitian, db: Db) -> MessageOut:
    m = db.get(Message, message_id)
    if m is None:
        raise HTTPException(404, "Message not found.")
    try:
        if body.action == "retry":
            if m.state != "FAILED" or not notify.automatic():
                raise ValueError("Only a failed automatic message can be tried again.")
            m.state, m.attempts, m.error, m.channel = "PENDING", 0, "", "auto"
        else:
            notify.mark(db, m, "SENT" if body.action == "sent" else "SKIPPED", staff)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from None
    db.commit()
    return message_out(db, m)


@app.get("/api/v1/kitchen/prep-sheet", response_model=PrepSheet)
def prep_sheet(_: Kitchen, db: Db, date: Optional[dt.date] = None) -> PrepSheet:
    return build_prep_sheet(db, date or today_ist())


@app.get("/api/v1/kitchen/dates")
def kitchen_dates(_: Kitchen) -> dict[str, dt.date]:
    return {"today": today_ist(), "next_start": first_delivery_date()}


@app.get("/api/v1/tasting-box", response_model=list[TastingBoxOut])
def list_tasting_boxes(_: Dietitian, db: Db) -> list[TastingBoxOut]:
    rows = db.scalars(select(TastingBox).order_by(TastingBox.created_at.desc())).all()
    return [
        TastingBoxOut(
            id=r.id,
            clinic_name=r.clinic_name,
            contact_name=r.contact_name,
            phone=r.phone,
            city=r.city,
            message=r.message,
            created_at=iso(r.created_at),
        )
        for r in rows
    ]
