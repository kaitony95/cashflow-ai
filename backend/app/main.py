from fastapi import FastAPI
from pydantic import BaseModel

from backend.app.routers import cash_loads, receipts, persistence

app = FastAPI(
    title="CashFlow AI API",
    description=(
        "ATM cash-load processing, "
        "AI receipt extraction and validation."
    ),
    version="0.2.0",
)


app.include_router(cash_loads.router)
app.include_router(receipts.router)
app.include_router(persistence.router)


class HealthResponse(BaseModel):
    status: str
    service: str


@app.get("/", tags=["System"])
def root():
    return {
        "service": "cashflow-api",
        "version": "0.2.0",
    }


@app.get("/health", tags=["System"])
def health():
    return HealthResponse(
        status="ok",
        service="cashflow-api",
    )
