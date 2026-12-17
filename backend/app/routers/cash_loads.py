from fastapi import APIRouter

from backend.app.schemas import CashLoadRequest, CashLoadResponse

router = APIRouter(
    prefix="/api/cash-loads",
    tags=["Cash Loads"],
)


@router.post(
    "/calculate",
    summary="Calculate ATM cash-load total",
    response_model=CashLoadResponse,
)
def calculate_cash_load(data: CashLoadRequest):
    total = data.denomination * data.bill_count

    return CashLoadResponse(
        atm_id=data.atm_id,
        currency=data.currency,
        denomination=data.denomination,
        bill_count=data.bill_count,
        cash_total=total,
        validation_status="valid",
    )