from pydantic import BaseModel, Field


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
