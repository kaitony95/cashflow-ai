from typing import Literal

from pydantic import BaseModel, Field, field_validator


class DenominationItem(BaseModel):
    value: int = Field(
        description="Banknote denomination, e.g. 100, 50, 20"
    )
    count: int = Field(
        description="Number of banknotes of this denomination"
    )


class ReceiptExtraction(BaseModel):
    atm_id: str | None = Field(
        description="ATM terminal ID, or null if missing"
    )
    date: str | None = Field(
        description="Receipt date in YYYY-MM-DD format, or null"
    )
    currency: str | None = Field(
        description="Currency code, e.g. CAD, or null"
    )
    denominations: list[DenominationItem] = Field(
        description="Banknote denominations and counts found"
    )
    reported_total: int | None = Field(
        description="Printed total amount, or null if absent"
    )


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
        description="Raw ATM receipt text",
        examples=[
            """
                Terminal: ATM-001. Currency CAD. 
                25 notes of $100. Total CAD 2500.
            """
        ],
    )


class ReceiptItemResponse(BaseModel):
    denomination: int
    bill_count: int


class StoredReceiptResponse(BaseModel):
    id: int
    atm_id: str
    receipt_date: str
    currency: str
    calculated_total: int | None
    reported_total: int | None
    validation_status: str
    items: list[ReceiptItemResponse]


class ErrorResponse(BaseModel):
    error_code: str
    message: str
