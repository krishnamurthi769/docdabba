"""SQLAlchemy models. SQLite now; set DATABASE_URL to move to PostgreSQL. No image is ever stored."""
from __future__ import annotations

import datetime as dt
import uuid
from typing import Iterator, Optional

from sqlalchemy import JSON, Date, DateTime, String, Text, create_engine, event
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
