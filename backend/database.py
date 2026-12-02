"""SQLAlchemy models. SQLite now; set DATABASE_URL to move to PostgreSQL. No image is ever stored."""
from __future__ import annotations

import datetime as dt
import uuid
from typing import Iterator, Optional

from sqlalchemy import JSON, Boolean, Date, DateTime, Integer, String, Text, UniqueConstraint, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

import settings

IS_SQLITE = settings.DATABASE_URL.startswith("sqlite")
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if IS_SQLITE else {},
    pool_pre_ping=not IS_SQLITE,
)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

if IS_SQLITE:

    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(connection, _record):  # noqa: ANN001
        cursor = connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA secure_delete=ON")  # overwrite deleted patient rows on disk
        cursor.close()


def utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def iso(value: Optional[dt.datetime]) -> Optional[str]:
    if value is None:
        return None
    if value.tzinfo is None:  # SQLite drops the zone; everything is written in UTC
        value = value.replace(tzinfo=dt.timezone.utc)
    return value.astimezone(dt.timezone.utc).isoformat()


class Base(DeclarativeBase):
    pass


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    reference: Mapped[str] = mapped_column(String(12), unique=True, index=True)
    # SCANNED is internal: analysed, but the family has not confirmed. Never listed, purged after 24 hours.
    status: Mapped[str] = mapped_column(String(40), index=True, default="SCANNED")
    confirm_token_hash: Mapped[str] = mapped_column(String(64))

    patient_name: Mapped[str] = mapped_column(String(80))
    phone: Mapped[str] = mapped_column(String(16))
    address: Mapped[str] = mapped_column(Text)
    allergies: Mapped[str] = mapped_column(String(300), default="")
    plan_code: Mapped[str] = mapped_column(String(20))

    consent_text: Mapped[str] = mapped_column(Text)
    consent_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True))

    extraction: Mapped[dict] = mapped_column(JSON)
    draft: Mapped[dict] = mapped_column(JSON)
    # What the dietitian approved. `draft` stays as the rules produced it, so edits can be audited.
    approved_plan: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    dietitian_notes: Mapped[str] = mapped_column(Text, default="")
    approved_by: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    start_date: Mapped[Optional[dt.date]] = mapped_column(Date, nullable=True, index=True)

    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    confirmed_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class Billing(Base):
    """One bill per approved order. Staff confirm every payment by hand against the bank."""

    __tablename__ = "billing"

    order_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    amount: Mapped[int] = mapped_column(Integer)  # whole rupees
    state: Mapped[str] = mapped_column(String(12), default="DUE")  # DUE, CLAIMED, PAID
    utr: Mapped[str] = mapped_column(String(40), default="")
    claimed_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    method: Mapped[str] = mapped_column(String(12), default="")
    confirmed_by: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    confirmed_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    note: Mapped[str] = mapped_column(String(300), default="")
    refund_amount: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    refund_ref: Mapped[str] = mapped_column(String(60), default="")
    refunded_by: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    refunded_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class Skip(Base):
    __tablename__ = "skips"
    __table_args__ = (UniqueConstraint("order_id", "date"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(String(36), index=True)
    date: Mapped[dt.date] = mapped_column(Date)
    by: Mapped[str] = mapped_column(String(80))
    at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Cancellation(Base):
    __tablename__ = "cancellations"

    order_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    from_date: Mapped[dt.date] = mapped_column(Date)  # no food from this date on
    by: Mapped[str] = mapped_column(String(80))
    reason: Mapped[str] = mapped_column(String(300), default="")
    at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Delivery(Base):
    __tablename__ = "deliveries"
    __table_args__ = (UniqueConstraint("order_id", "date", "box"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(String(36), index=True)
    date: Mapped[dt.date] = mapped_column(Date, index=True)
    box: Mapped[str] = mapped_column(String(8))  # morning, evening
    state: Mapped[str] = mapped_column(String(10))  # DELIVERED, MISSED
    note: Mapped[str] = mapped_column(String(300), default="")
    by: Mapped[str] = mapped_column(String(80))
    at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class OrderOptions(Base):
    """Set when a dietitian approves: which protocol the plan came from, and whether the family may change dishes."""

    __tablename__ = "order_options"

    order_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    protocol_code: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    swaps_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    by: Mapped[str] = mapped_column(String(80))


class Choice(Base):
    """One dish the family chose instead of the approved one. Day is the plan day, so a skipped date keeps it."""

    __tablename__ = "choices"
    __table_args__ = (UniqueConstraint("order_id", "day", "box", "position"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(String(36), index=True)
    day: Mapped[int] = mapped_column(Integer)
    box: Mapped[str] = mapped_column(String(8))
    position: Mapped[int] = mapped_column(Integer)
    chosen: Mapped[str] = mapped_column(String(120))
    by: Mapped[str] = mapped_column(String(80))
    at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DataRequest(Base):
    """A family asking for a copy of their data, or a correction."""

    __tablename__ = "data_requests"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    order_id: Mapped[str] = mapped_column(String(36), index=True)
    kind: Mapped[str] = mapped_column(String(10))  # copy, correct
    note: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    done_by: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    done_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class Erasure(Base):
    """What stays after a record is erased: money and dates for the accounts. Nothing about the person."""

    __tablename__ = "erasures"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    reference: Mapped[str] = mapped_column(String(12), index=True)
    by: Mapped[str] = mapped_column(String(80))
    reason: Mapped[str] = mapped_column(String(60))
    at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    amount: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    method: Mapped[str] = mapped_column(String(12), default="")
    utr: Mapped[str] = mapped_column(String(40), default="")
    paid_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    refund_amount: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    refund_ref: Mapped[str] = mapped_column(String(60), default="")


class ProtocolSignOff(Base):
    """A Registered Dietitian's approval of one exact version of a protocol. Rows are never edited."""

    __tablename__ = "protocol_sign_offs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(40), index=True)
    fingerprint: Mapped[str] = mapped_column(String(64))
    signed_by: Mapped[str] = mapped_column(String(80))
    registration_no: Mapped[str] = mapped_column(String(40))
    signed_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class TastingBox(Base):
    __tablename__ = "tasting_box_requests"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    clinic_name: Mapped[str] = mapped_column(String(120))
    contact_name: Mapped[str] = mapped_column(String(80))
    phone: Mapped[str] = mapped_column(String(16))
    city: Mapped[str] = mapped_column(String(80))
    message: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


def create_tables() -> None:
    Base.metadata.create_all(engine)


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
