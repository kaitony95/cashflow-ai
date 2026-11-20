from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="CashFlow AI API",
    description="Financial document automation backend",
    version="0.1.0",
)


class HealthResponse(BaseModel):
    status: str
    service: str


@app.get("/")
def root():
    return {
        "message": "Welcome to CashFlow AI",
        "version": "0.1.0",
    }


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        service="cashflow-api",
    )
