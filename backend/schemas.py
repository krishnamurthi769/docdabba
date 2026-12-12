"""Pydantic v2 models: what the vision model may return, and what the API speaks."""
from __future__ import annotations

import math
import re
from datetime import date
from typing import Literal, Optional

from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field, field_validator

DocumentType = Literal[
    "prescription", "discharge_summary", "lab_report", "imaging_report", "newborn_record", "other_medical", "not_medical",
    "unreadable",
]
Condition = Literal[
    "typhoid", "dengue", "viral_fever", "malaria", "chikungunya", "respiratory_infection", "urinary_infection",
    "gastroenteritis", "gastritis", "jaundice", "piles_fissure", "post_surgery", "fracture", "maternity", "diabetes",
    "hypertension", "anaemia", "tuberculosis", "thyroid", "senior_care", "kidney_disease", "liver_cirrhosis",
    "pancreatitis", "cancer", "heart_failure", "pregnancy", "stroke", "kidney_stone", "ibd", "other", "unknown",
]
AgeBand = Literal["child", "adult", "senior", "unknown"]
FeverStatus = Literal["active_high", "recovering", "afebrile", "unknown"]
DrugClass = Literal[
    "fluoroquinolone", "macrolide", "cephalosporin", "antidiabetic", "antipyretic", "tetracycline", "iron",
    "thyroid_hormone", "vitamin_k_antagonist", "potassium_sparing", "ace_inhibitor_arb", "antitubercular",
    "bisphosphonate", "linezolid", "steroid", "other", "unknown",
]
Comorbidity = Literal[
    "diabetes", "hypertension", "kidney_disease", "pregnancy", "heart_disease", "heart_failure", "liver_disease", "thyroid",
    "anaemia", "cancer", "swallowing_difficulty", "none",
]
Stage = Literal["stage_1", "stage_2", "stage_3", "steady"]
# "typhoid" is the Fever & Typhoid Care package; the code is kept so saved orders stay valid.
PlanCode = Literal["auto", "typhoid", "digestive", "post_surgery", "maternity", "long_term", "personal"]
OrderStatus = Literal["PENDING_DIETITIAN_APPROVAL", "MANUAL_REVIEW_REQUIRED", "APPROVED"]


# --------------------------------------------------------------------------- what the AI may return
# No field here can carry a meal or a diet plan. That is deliberate: the model reads, it never prescribes.
PageType = Literal[
    "prescription", "discharge_summary", "lab_report", "imaging_report", "other_medical", "not_medical", "unreadable"
]
CertaintyCode = Literal["confirmed", "suspected", "ruled_out", "past", "family_history"]
TestFlag = Literal["high", "low", "normal", "positive", "negative", "unclear"]
PhotoProblem = Literal["blurred", "dark", "glare", "cut_off", "too_far", "covered", "crumpled"]


class ReadLine(BaseModel):
    text: str
    clear: bool


class ReadDiagnosis(BaseModel):
    as_written: str
    condition: Condition
    certainty: CertaintyCode
    main_reason: bool
    clear: bool


class ReadMedicine(BaseModel):
    name: str = Field(description="Brand or generic exactly as written, without dose.")
    drug_class_guess: DrugClass
    clear: bool


class ReadTest(BaseModel):
    name: str
    result: str
    unit: Optional[str]
    reference: Optional[str]
    flag: TestFlag
    clear: bool


class Reading(BaseModel):
    """One look at the document. `lines` comes first so the model transcribes before it fills anything else."""

    lines: list[ReadLine]
    rotate_clockwise: Literal[0, 90, 180, 270]
    photo_problems: list[PhotoProblem]
    document_types: list[PageType]
    handwritten: bool
    newborn: bool
    instructions_found: bool
    diagnoses: list[ReadDiagnosis]
    medicines: list[ReadMedicine]
    comorbidities: list[Comorbidity]
    tests: list[ReadTest]
    imaging_findings: list[str]
    allergies_written: list[str]
    age_as_written: Optional[str]
    fever_status: FeverStatus
    doctor_diet_notes: Optional[str]
    legibility_score: float
    uncertainty_notes: list[str]

    @field_validator("legibility_score")
    @classmethod
    def _fail_safe_score(cls, value: float) -> float:
        # An impossible score (NaN, 85, -1) is not trusted. It becomes 0.0, which forces manual review.
        return value if math.isfinite(value) and 0.0 <= value <= 1.0 else 0.0


# --------------------------------------------------------------------------- what is kept
class Medication(BaseModel):
    brand_or_generic: str = Field(description="Medicine name exactly as written on the document.")
    drug_class_guess: DrugClass
    clear: bool = True


class Diagnosis(BaseModel):
    as_written: str
    certainty: CertaintyCode


class TestResult(BaseModel):
    __test__ = False  # not a pytest class

    name: str
    result: str
    unit: str = ""
    reference: str = ""
    flag: TestFlag
    clear: bool = True


class PrescriptionExtraction(BaseModel):
    document_type: DocumentType
    primary_condition: Condition
    diagnosis_as_written: Optional[str] = Field(description="The diagnosis exactly as written. Null if none.")
    age_band: AgeBand = Field(description="child is under 12, senior is 65 or over. unknown if age is not written.")
    fever_status: FeverStatus
    medications: list[Medication]
    comorbidities: list[Comorbidity]
    lab_flags: list[str] = Field(description="Abnormal or diagnostic findings, e.g. 'Widal Positive', 'HbA1c 7.8%'.")
    doctor_diet_notes: Optional[str] = Field(description="Diet advice written by the doctor, verbatim. Null if none.")
    legibility_score: float = Field(description="0.0 (unreadable) to 1.0 (every word certain).")
    uncertainty_notes: list[str]
    # Added later; older orders do not have these.
    diagnoses: list[Diagnosis] = []
    also_conditions: list[Condition] = []
    suggested_condition: Optional[Condition] = None
    suggestion_reason: str = ""
    family_condition: Optional[Condition] = None
    tests: list[TestResult] = []
    imaging_findings: list[str] = []
    allergies_written: list[str] = []
    photo_problems: list[PhotoProblem] = []
    newborn: bool = False
    disagreements: list[str] = []
    critical_results: list[str] = []
    readings: int = 1

    @field_validator("legibility_score")
    @classmethod
    def _fail_safe_score(cls, value: float) -> float:
        return value if math.isfinite(value) and 0.0 <= value <= 1.0 else 0.0


# --------------------------------------------------------------------------- diet draft


class DayPlan(BaseModel):
    day: int = Field(ge=1, le=7)
    stage: Stage
    stage_label: str = Field(default="", max_length=60)
    morning: list[str] = Field(min_length=1, max_length=8)
    evening: list[str] = Field(min_length=1, max_length=8)
    purpose: str = Field(default="", max_length=300)

    @field_validator("morning", "evening")
    @classmethod
    def _clean_dishes(cls, dishes: list[str]) -> list[str]:
        cleaned = [re.sub(r"\s+", " ", d).strip() for d in dishes]
        cleaned = [d for d in cleaned if d]
        if not cleaned:
            raise ValueError("each box needs at least one dish")
        if any(len(d) > 120 for d in cleaned):
            raise ValueError("dish names are limited to 120 characters")
        return cleaned


class DietDraft(BaseModel):
    status: Literal["PENDING_DIETITIAN_APPROVAL", "MANUAL_REVIEW_REQUIRED"]
    protocol_code: Optional[str] = None
    starting_stage: Optional[Stage] = None
    plan: list[DayPlan] = []
    clinical_alerts: list[str] = []
    sticker_alerts: list[str] = []
    kitchen_modifiers: list[str] = []
    manual_review_reasons: list[str] = []
    danger_signs: list[str] = []
    forbidden_tags: list[str] = []
    selected_plan: PlanCode = "auto"  # what the family picked


# --------------------------------------------------------------------------- API


class ScanResult(BaseModel):
    order_id: str
    reference: str
    confirm_token: str
    plan_code: PlanCode
    extraction: PrescriptionExtraction
    draft: DietDraft


class ConfirmRequest(BaseModel):
    confirm_token: str = Field(min_length=20, max_length=100)


class ConditionRequest(BaseModel):
    confirm_token: str = Field(min_length=20, max_length=100)
    condition: Condition


class ConfirmResult(BaseModel):
    order_id: str
    reference: str
    status: OrderStatus
    whatsapp_url: Optional[str]


class ServiceDay(BaseModel):
    date: date
    day: Optional[int]
    skipped: bool
    locked: bool
    stage: Optional[Stage]
    stage_label: str
    morning: list[str]
    evening: list[str]
    morning_state: Optional[Literal["DELIVERED", "MISSED"]]
    evening_state: Optional[Literal["DELIVERED", "MISSED"]]


class MenuDish(BaseModel):
    name: str
    contains: Optional[list[str]]
    original: Optional[str]  # the approved dish, when the family chose another
    options: list[str]
    removable: bool = False
    removed: bool = False
    restorable: bool = False


class ExtraOut(BaseModel):
    day: int
    box: Literal["morning", "evening"]
    kind: str
    item: str
    price: int


class ExtraOffer(BaseModel):
    kind: str
    label: str
    price: int


class MenuDay(BaseModel):
    day: int
    date: Optional[date]
    locked: bool
    stage: Stage
    stage_label: str
    morning: list[MenuDish]
    evening: list[MenuDish]
    extras: list[ExtraOut] = []
    extra_offers: list[ExtraOffer] = []
    address: Optional[str] = None  # set only when this day goes somewhere else


class ExtraRequest(BaseModel):
    day: int = Field(ge=1, le=7)
    box: Literal["morning", "evening"]
    kind: Literal["caregiver_meal", "coconut_water", "fruit_bowl", "extra_soup"]
    add: bool


class AddressRequest(BaseModel):
    date: date
    address: Optional[str] = Field(default=None, max_length=400)

    @field_validator("address", mode="before")
    @classmethod
    def _clean(cls, v: object) -> object:
        if isinstance(v, str):
            v = " ".join(v.split())
            if v and len(v) < 8:
                raise ValueError("Write the full address, at least 8 characters.")
            return v or None
        return v


class ChoiceOut(BaseModel):
    day: int
    box: Literal["morning", "evening"]
    original: str
    chosen: str
    by: str


class ChooseRequest(BaseModel):
    day: int = Field(ge=1, le=7)
    box: Literal["morning", "evening"]
    position: int = Field(ge=0, le=7)
    dish: str = Field(max_length=120)  # empty: leave this side item out


class ChoicesAction(BaseModel):
    allow: Optional[bool] = None
    reset: bool = False


class EraseRequest(BaseModel):
    confirm: Literal["DELETE"]
    reason: str = Field(default="", max_length=60)


class DataRequestIn(BaseModel):
    kind: Literal["copy", "correct"]
    note: str = Field(default="", max_length=500)


class DataRequestOut(BaseModel):
    id: int
    order_id: str
    reference: str
    patient_name: str
    phone: str
    kind: Literal["copy", "correct"]
    note: str
    created_at: str
    done_by: Optional[str]
    done_at: Optional[str]


class ErasureOut(BaseModel):
    reference: str
    by: str
    reason: str
    at: str
    amount: Optional[int]


class PrivacyOut(BaseModel):
    retention_days: int
    enquiry_retention_days: int
    requests: list[DataRequestOut]
    erasures: list[ErasureOut]


class BillingOut(BaseModel):
    amount: int
    state: Literal["DUE", "CLAIMED", "PAID"]
    utr: str
    utr_used_on: list[str]  # other orders that gave the same payment number
    method: str
    claimed_at: Optional[str]
    confirmed_by: Optional[str]
    confirmed_at: Optional[str]
    note: str
    refund_due: int
    refund_amount: Optional[int]
    refund_ref: str
    refunded_by: Optional[str]


class CancelOut(BaseModel):
    from_date: date
    by: str
    reason: str
    at: str


OrderState = Literal["REVIEW", "PAY", "CHECKING", "SCHEDULED", "ACTIVE", "DONE", "CANCELLED"]


class OrderOut(BaseModel):
    id: str
    reference: str
    status: OrderStatus
    created_at: str
    confirmed_at: Optional[str]
    approved_at: Optional[str]
    approved_by: Optional[str]
    patient_name: str
    phone: str
    address: str
    allergies: str
    plan_code: PlanCode
    extraction: PrescriptionExtraction
    draft: DietDraft
    approved_plan: Optional[list[DayPlan]]
    dietitian_notes: str
    start_date: Optional[date]
    referred_by: str = ""
    state: OrderState
    listed_price: Optional[int]
    billing: Optional[BillingOut]
    cancellation: Optional[CancelOut]
    days: list[ServiceDay]
    warnings: list[str]
    customer_whatsapp_url: str
    swaps_allowed: bool
    choices: list[ChoiceOut]
    extras: list[ExtraOut] = []
    erase_blocked: Optional[str]


class PaymentAction(BaseModel):
    action: Literal["confirm", "reject", "amount"]
    method: Literal["upi", "cash", "bank"] = "upi"
    reference: str = Field(default="", max_length=40)
    note: str = Field(default="", max_length=300)
    amount: Optional[int] = Field(default=None, ge=1, le=100_000)


class CancelRequest(BaseModel):
    reason: str = Field(default="", max_length=300)


class RefundRequest(BaseModel):
    reference: str = Field(min_length=3, max_length=60)


class DayRequest(BaseModel):
    date: date


class DeliveryMark(BaseModel):
    order_id: str = Field(max_length=36)
    date: date
    box: Literal["morning", "evening"]
    state: Optional[Literal["DELIVERED", "MISSED"]]
    note: str = Field(default="", max_length=300)


class CookingVideoIn(BaseModel):
    date: date
    box: Literal["morning", "evening"]
    url: str = Field(min_length=12, max_length=300)

    @field_validator("url")
    @classmethod
    def _url(cls, v: str) -> str:
        v = v.strip()
        if not re.fullmatch(r"https://[^\s<>\"']+", v):
            raise ValueError("Paste the full video link, starting with https://")
        return v


class CookingVideoOut(BaseModel):
    date: date
    box: Literal["morning", "evening"]
    url: str
    by: str
    sent_to: int  # families it has been queued for


class DeliveryStop(BaseModel):
    order_id: str
    reference: str
    patient_name: str
    phone: str
    address: str
    day: int
    morning_state: Optional[Literal["DELIVERED", "MISSED"]]
    evening_state: Optional[Literal["DELIVERED", "MISSED"]]
    morning_note: str
    evening_note: str
    collect: int = 0  # rupees for extras, paid at the door
    extras: list[str] = []
    address_changed: bool = False


class DeliverySheet(BaseModel):
    date: date
    stops: list[DeliveryStop]
    taste: list["TasteOut"] = []


Clean = Annotated[str, BeforeValidator(lambda v: " ".join(v.split()) if isinstance(v, str) else v)]


class ManualOrder(BaseModel):
    """An order staff type in from a WhatsApp chat. The photo stays in WhatsApp and is never uploaded here."""

    patient_name: Clean = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=20)
    address: Clean = Field(min_length=8, max_length=400)
    allergies: Clean = Field(default="", max_length=300)
    consent_note: Clean = Field(min_length=3, max_length=200)
    consent_confirmed: Literal[True]
    condition: Condition
    diagnosis_as_written: Clean = Field(min_length=2, max_length=200)
    age_band: AgeBand
    fever_status: FeverStatus = "unknown"
    medicines: list[Clean] = Field(default=[], max_length=20)
    comorbidities: list[Comorbidity] = Field(default=[], max_length=11)
    doctor_diet_notes: Clean = Field(default="", max_length=400)
    referred_by: Clean = Field(default="", max_length=80)

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalise_indian_mobile(v)

    @field_validator("medicines")
    @classmethod
    def _medicines(cls, v: list[str]) -> list[str]:
        if any(len(m) > 80 for m in v):
            raise ValueError("Write each medicine on its own line, up to 80 characters.")
        return [m for m in v if m]


class TasteRequest(BaseModel):
    name: Clean = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=20)
    address: Clean = Field(min_length=8, max_length=400)
    allergies: Clean = Field(default="", max_length=300)
    date: date
    slot: Literal["morning", "evening"]
    consent: Literal[True]

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalise_indian_mobile(v)


class ItemRequest(BaseModel):
    name: Clean = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=20)
    address: Clean = Field(min_length=8, max_length=400)
    allergies: Clean = Field(default="", max_length=300)
    date: date
    slot: Literal["morning", "evening"]
    items: dict[str, int] = Field(max_length=10)
    consent: Literal[True]

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalise_indian_mobile(v)


class ItemOffer(BaseModel):
    code: str
    name: str
    contains: Optional[list[str]]
    price: Optional[int]


class ItemInfo(BaseModel):
    items: list[ItemOffer]
    dates: list[date]
    max_quantity: int


class TasteDish(BaseModel):
    name: str
    contains: Optional[list[str]]


class TasteInfo(BaseModel):
    menu: list[TasteDish]
    price: Optional[int]
    dates: list[date]


class TasteBooked(BaseModel):
    reference: str
    date: date
    slot: Literal["morning", "evening"]
    price: Optional[int]


class TasteOut(BaseModel):
    id: int
    reference: str
    name: str
    phone: str
    address: str
    allergies: str
    date: date
    slot: Literal["morning", "evening"]
    amount: Optional[int]
    state: Literal["NEW", "CONFIRMED", "DELIVERED", "MISSED", "CANCELLED"]
    note: str
    by: str
    created_at: str
    items: list[str] = []  # single-item orders: what to cook and carry


class TasteMove(BaseModel):
    action: Literal["confirm", "deliver", "miss", "cancel", "reopen"]
    note: str = Field(default="", max_length=300)


class MessageOut(BaseModel):
    id: int
    event: str
    reference: str
    name: str
    phone: str
    body: str
    state: Literal["PENDING", "SENT", "FAILED", "SKIPPED"]
    channel: Literal["manual", "auto"]
    error: str
    by: str
    created_at: str
    sent_at: Optional[str]


class MessagesOut(BaseModel):
    automatic: bool
    waiting: int
    messages: list[MessageOut]


class MessageAction(BaseModel):
    action: Literal["sent", "skip", "retry"]


class CookingHelpRequest(BaseModel):
    name: Clean = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=20)
    dishes: list[str] = Field(min_length=1, max_length=5)
    how: Literal["call", "video"]
    when: Clean = Field(default="", max_length=80)
    note: Clean = Field(default="", max_length=300)
    consent: Literal[True]

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalise_indian_mobile(v)


class CookingHelpOut(BaseModel):
    id: int
    name: str
    phone: str
    dishes: list[str]
    how: str
    when: str
    note: str
    state: Literal["NEW", "DONE"]
    done_by: str
    created_at: str


class FamilyRecipeIn(BaseModel):
    name: Clean = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=20)
    title: Clean = Field(min_length=3, max_length=120)
    ingredients: str = Field(min_length=10, max_length=2000)
    method: str = Field(min_length=20, max_length=4000)
    suggested_for: Clean = Field(default="", max_length=200)
    consent: Literal[True]

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalise_indian_mobile(v)

    @field_validator("ingredients", "method")
    @classmethod
    def _text(cls, v: str) -> str:
        return "\n".join(line.strip() for line in v.strip().splitlines() if line.strip())


class FamilyRecipeOut(BaseModel):
    id: int
    by: str  # first name only
    title: str
    ingredients: str
    method: str
    conditions: list[str]
    note: str
    may_contain: list[str]


class FamilyRecipeReview(FamilyRecipeOut):
    name: str
    phone: str
    suggested_for: str
    state: Literal["PENDING", "APPROVED", "REJECTED"]
    claims: list[str]
    created_at: str


class ReviewRequest(BaseModel):
    action: Literal["approve", "reject"]
    conditions: list[str] = Field(default=[], max_length=20)
    note: Clean = Field(default="", max_length=400)


class TrackRequest(BaseModel):
    reference: str = Field(max_length=20)
    phone: str = Field(max_length=20)

    @field_validator("reference")
    @classmethod
    def _reference(cls, v: str) -> str:
        bare = re.sub(r"[^A-Z0-9]", "", v.upper())
        kind = "DD"
        if len(bare) == 8 and bare[:2] in ("DD", "TB", "IT"):
            kind, bare = bare[:2], bare[2:]
        if not re.fullmatch(r"[A-Z0-9]{6}", bare):
            raise ValueError("Enter the reference we gave you, like DD-ABC234 for a plan, TB-ABC234 for a taste box or IT-ABC234 for items.")
        return f"{kind}-{bare}"

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalise_indian_mobile(v)


class ClaimRequest(BaseModel):
    utr: str = Field(max_length=40)

    @field_validator("utr")
    @classmethod
    def _utr(cls, v: str) -> str:
        v = re.sub(r"\s", "", v)
        if not re.fullmatch(r"[0-9]{12}", v):
            raise ValueError("Enter the 12-digit UPI transaction number (UTR) from your payment app.")
        return v


class UpiOut(BaseModel):
    link: str
    qr: str
    upi_id: str
    name: str


class TrackOut(BaseModel):
    """What a family sees. No diagnosis, medicine, address or phone number."""

    reference: str
    first_name: str
    plan_name: str
    state: OrderState
    amount: Optional[int]
    paid: bool
    upi: Optional[UpiOut]
    payment_note: str
    days: list[ServiceDay]
    skips_left: int
    can_cancel: bool
    cancelled_from: Optional[date]
    refund_if_cancelled: int
    refund_due: int
    refunded: Optional[int]
    stickers: list[str]
    danger_signs: list[str]
    approved_by: Optional[str]
    menu: list[MenuDay]
    can_choose: bool
    erase_blocked: Optional[str]
    open_requests: list[str]


class TasteStatus(BaseModel):
    """What a family sees about their taste box: no address or phone number."""

    reference: str
    first_name: str
    date: date
    slot: Literal["morning", "evening"]
    state: Literal["NEW", "CONFIRMED", "DELIVERED", "MISSED", "CANCELLED"]
    price: Optional[int]
    menu: list[TasteDish]
    can_cancel: bool


class TasteCancel(BaseModel):
    reference: str = Field(max_length=20)
    phone: str = Field(max_length=20)
    reason: str = Field(default="", max_length=200)

    _reference = field_validator("reference")(TrackRequest._reference.__func__)
    _phone = field_validator("phone")(TrackRequest._phone.__func__)


class TrackLogin(BaseModel):
    """A plan comes with a token for the order page. A taste box is shown as it is."""

    token: Optional[str] = None
    order: Optional[TrackOut] = None
    taste: Optional[TasteStatus] = None


class ApproveRequest(BaseModel):
    plan: Optional[list[DayPlan]] = None
    dietitian_notes: str = Field(default="", max_length=2000)
    start_date: Optional[date] = None
    override_red_list: bool = False
    protocol_code: Optional[str] = Field(default=None, max_length=40)
    amount: Optional[int] = Field(default=None, ge=1, le=100_000)
    allow_swaps: Optional[bool] = None  # None: allowed unless the order needed manual review

    @field_validator("plan")
    @classmethod
    def _seven_days(cls, plan: Optional[list[DayPlan]]) -> Optional[list[DayPlan]]:
        if plan is not None and [d.day for d in plan] != list(range(1, 8)):
            raise ValueError("the plan must cover days 1 to 7, in order")
        return plan


class DishCount(BaseModel):
    dish: str
    portions: int


class ModifierCount(BaseModel):
    label: str
    count: int


class PrepLabel(BaseModel):
    reference: str
    patient_name: str
    day: int
    stage: Stage
    stage_label: str
    modifiers: list[str]
    sticker_alerts: list[str]
    allergies: str
    dietitian_notes: str
    morning: list[str]
    evening: list[str]


class PrepSheet(BaseModel):
    date: date
    patients: int
    morning: list[DishCount]
    evening: list[DishCount]
    modifiers: list[ModifierCount]
    modifier_summary: str
    labels: list[PrepLabel]
    awaiting_payment: int = 0
    taste_boxes: int = 0


class ApproveResult(BaseModel):
    order: OrderOut
    prep_sheet: PrepSheet


class AvoidOut(BaseModel):
    title: str
    why: str


class StageOut(BaseModel):
    code: Stage
    label: str
    purpose: str
    days: list[int]
    menus: list[dict[str, list[str]]]


class ProtocolOut(BaseModel):
    code: str
    name: str
    package: PlanCode
    summary: str
    from_playbook: bool
    stages: list[StageOut]
    avoid: list[AvoidOut]
    danger: list[str]


class ProtocolState(ProtocolOut):
    active: bool
    signed_by: Optional[str]
    registration_no: Optional[str]
    signed_at: Optional[str]
    changed_since_sign_off: bool


class SignOffRequest(BaseModel):
    registration_no: str = Field(min_length=3, max_length=40)
    confirmed: bool

    @field_validator("registration_no", mode="before")
    @classmethod
    def _strip(cls, v: object) -> object:
        return v.strip() if isinstance(v, str) else v


class LoginRequest(BaseModel):
    pin: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=2, max_length=80)


class LoginResult(BaseModel):
    token: str
    name: str
    role: Literal["admin", "dietitian", "ops", "kitchen", "rider"] = "admin"
    expires_in: int


def normalise_indian_mobile(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if not re.fullmatch(r"[6-9][0-9]{9}", digits):
        raise ValueError("Enter a 10-digit Indian mobile number.")
    return f"+91{digits}"


class TastingBoxRequest(BaseModel):
    clinic_name: str = Field(min_length=2, max_length=120)
    contact_name: str = Field(min_length=2, max_length=80)
    phone: str = Field(max_length=20)
    city: str = Field(min_length=2, max_length=80)
    message: str = Field(default="", max_length=1000)

    @field_validator("clinic_name", "contact_name", "city", "message", mode="before")
    @classmethod
    def _strip(cls, v: object) -> object:
        return v.strip() if isinstance(v, str) else v

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        return normalise_indian_mobile(v)


class TastingBoxOut(BaseModel):
    id: int
    clinic_name: str
    contact_name: str
    phone: str
    city: str
    message: str
    created_at: str


DeliverySheet.model_rebuild()
