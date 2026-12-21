from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.db.models import (
    ATM,
    AuditLog,
    Receipt,
    ReceiptItem,
)
from backend.app.schemas import ReceiptExtraction
from backend.app.validation import validate_receipt


def create_receipt(
    db: Session,
    data: ReceiptExtraction,
) -> Receipt:
    """
    Store a structured ATM receipt in one transaction.

    Day 5 accepts valid receipts and total mismatches.
    Other validation issues are rejected.
    """
    validation = validate_receipt(data)

    allowed_issues = {
        "Reported total does not match calculated total"
    }

    blocking_issues = [
        issue
        for issue in validation.issues
        if issue not in allowed_issues
    ]

    if blocking_issues:
        raise ValueError("; ".join(blocking_issues))

    try:
        receipt_date = date.fromisoformat(data.date)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "Receipt date must use YYYY-MM-DD"
        ) from exc

    try:
        atm = db.scalar(
            select(ATM).where(ATM.atm_id == data.atm_id)
        )

        if atm is None:
            atm = ATM(atm_id=data.atm_id)
            db.add(atm)
            db.flush()

        receipt = Receipt(
            atm_id=atm.id,
            receipt_date=receipt_date,
            currency=data.currency,
            reported_total=data.reported_total,
            calculated_total=validation.calculated_total,
            validation_status=validation.validation_status,
        )

        db.add(receipt)
        db.flush()

        for item in data.denominations:
            db.add(
                ReceiptItem(
                    receipt_id=receipt.id,
                    denomination=item.value,
                    bill_count=item.count,
                )
            )

        db.add(
            AuditLog(
                receipt_id=receipt.id,
                event_type="RECEIPT_CREATED",
                details={
                    "validation_status":
                        validation.validation_status,
                    "issues": validation.issues,
                },
            )
        )

        db.commit()
        return receipt

    except Exception:
        db.rollback()
        raise


def get_receipt(
    db: Session,
    receipt_id: int,
) -> Receipt | None:
    return db.scalar(
        select(Receipt)
        .options(
            selectinload(Receipt.atm),
            selectinload(Receipt.items),
            selectinload(Receipt.audit_logs),
        )
        .where(Receipt.id == receipt_id)
    )


def get_atm_receipts(
    db: Session,
    atm_id: str,
) -> list[Receipt]:
    return list(
        db.scalars(
            select(Receipt)
            .join(ATM)
            .where(ATM.atm_id == atm_id)
            .order_by(Receipt.created_at.desc(), Receipt.id.desc())
        ).all()
    )
