import logging
from typing import Literal

from fastapi import FastAPI, HTTPException
from openai import OpenAIError
from pydantic import BaseModel, Field, field_validator

from backend.app.processing import (
    ProcessingResult,
    process_receipt,
)

logger = logging.getLogger(__name__)


app = FastAPI(
    title="CashFlow AI API",
    description="Financial document automation backend",
    version="0.2.0",
)


class HealthResponse(BaseModel):
    status: str
    service: str


class CashLoadRequest(BaseModel):
    atm_id: str = Field(min_length=1)
    denomination: Literal[5, 10, 20, 50, 100]
    bill_count: int = Field(gt=0, le=10000, strict=True)
    currency: Literal["CAD"]

    @field_validator("atm_id")
    @classmethod
    def validate_atm_id(cls, value: str) -> str:
        value = value.strip()

        if not value.startswith("ATM-"):
            raise ValueError(
                "ATM ID must begin with ATM-"
            )

        if len(value) <= 4:
            raise ValueError(
                "ATM ID must include a terminal number"
            )

        return value


class CashLoadResponse(BaseModel):
    atm_id: str
    currency: str
    denomination: int
    bill_count: int
    cash_total: int
    validation_status: str

class ReceiptTextRequest(BaseModel):
    text: str = Field(
        min_length=10,
        max_length=20000,
    )


@app.get("/")
def root():
    return {
        "message": "Welcome to CashFlow AI",
        "version": "0.2.0",
    }


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        service="cashflow-api",
    )


@app.post(
    "/api/cash-loads/calculate",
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


@app.post(
    "/api/receipts/extract",
    response_model=ProcessingResult,
)
def extract_receipt_endpoint(
    request: ReceiptTextRequest,
):
    try:
        result = process_receipt(request.text)
        return result

    except (OpenAIError, ValueError):
        logger.exception("Receipt extraction failed")
        raise HTTPException(
            status_code=502,
            detail="AI extraction service failed",
        )
