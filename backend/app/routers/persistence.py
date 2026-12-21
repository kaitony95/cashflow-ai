from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.db.repositories import (
    create_receipt,
    get_receipt,
    get_atm_receipts,
)
from backend.app.db.models import Receipt
from backend.app.schemas import (
    ReceiptExtraction,
    StoredReceiptResponse,
)


router = APIRouter(tags=["Persistence"])


def serialize_receipt(
    receipt: Receipt,
) -> StoredReceiptResponse:
    return StoredReceiptResponse(
        id=receipt.id,
        atm_id=receipt.atm.atm_id,
        receipt_date=receipt.receipt_date.isoformat(),
        currency=receipt.currency,
        calculated_total=receipt.calculated_total,
        reported_total=receipt.reported_total,
        validation_status=receipt.validation_status,
        items=[
            {
                "denomination": item.denomination,
                "bill_count": item.bill_count,
            }
            for item in receipt.items
        ],
    )


@router.post(
    "/api/receipts/store",
    response_model=StoredReceiptResponse,
    status_code=201,
)
def store_receipt(
    request: ReceiptExtraction,
    db: Session = Depends(get_db),
):
    try:
        created = create_receipt(db, request)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    saved = get_receipt(db, created.id)
    return serialize_receipt(saved)


@router.get(
    "/api/receipts/{receipt_id}",
    response_model=StoredReceiptResponse,
)
def read_receipt(
    receipt_id: int,
    db: Session = Depends(get_db),
):
    receipt = get_receipt(db, receipt_id)

    if receipt is None:
        raise HTTPException(
            status_code=404,
            detail="Receipt not found",
        )

    return serialize_receipt(receipt)


@router.get(
    "/api/atms/{atm_id}/receipts",
    response_model=list[StoredReceiptResponse],
)
def read_atm_receipts(
    atm_id: str,
    db: Session = Depends(get_db),
):
    receipts = get_atm_receipts(db, atm_id)

    return [
        serialize_receipt(get_receipt(db, receipt.id))
        for receipt in receipts
    ]
