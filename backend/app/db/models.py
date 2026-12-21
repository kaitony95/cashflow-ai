from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base


class ATM(Base):
    __tablename__ = "atms"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    atm_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    receipts: Mapped[list["Receipt"]] = relationship(
        back_populates="atm",
    )


class Receipt(Base):
    __tablename__ = "receipts"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    atm_id: Mapped[int] = mapped_column(
        ForeignKey("atms.id"),
        nullable=False,
        index=True,
    )

    receipt_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
    )

    reported_total: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    calculated_total: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    validation_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    atm: Mapped["ATM"] = relationship(
        back_populates="receipts",
    )

    items: Mapped[list["ReceiptItem"]] = relationship(
        back_populates="receipt",
    )

    audit_logs: Mapped[list["AuditLog"]] = relationship(
        back_populates="receipt",
    )


class ReceiptItem(Base):
    __tablename__ = "receipt_items"

    __table_args__ = (
        UniqueConstraint(
            "receipt_id",
            "denomination",
            name="uq_receipt_denomination",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    receipt_id: Mapped[int] = mapped_column(
        ForeignKey("receipts.id"),
        nullable=False,
        index=True,
    )

    denomination: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    bill_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    receipt: Mapped["Receipt"] = relationship(
        back_populates="items",
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    receipt_id: Mapped[int] = mapped_column(
        ForeignKey("receipts.id"),
        nullable=False,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    details: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    receipt: Mapped["Receipt"] = relationship(
        back_populates="audit_logs",
    )
