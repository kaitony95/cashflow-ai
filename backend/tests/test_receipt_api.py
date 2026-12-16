from fastapi.testclient import TestClient

from backend.app import extraction
from backend.app.main import app
from backend.app.schemas import (
    DenominationItem,
    ReceiptExtraction,
)

client = TestClient(app)


def fake_extract_receipt(text: str) -> ReceiptExtraction:
    return ReceiptExtraction(
        atm_id="ATM-001",
        date="2026-12-15",
        currency="CAD",
        denominations=[
            DenominationItem(value=100, count=25),
            DenominationItem(value=50, count=40),
            DenominationItem(value=20, count=100),
        ],
        reported_total=6500,
    )


def test_06_receipt_api(monkeypatch):
    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        fake_extract_receipt,
    )

    response = client.post(
        "/api/receipts/extract",
        json={
            "text": "Example ATM replenishment receipt text."
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["extraction"]["atm_id"] == "ATM-001"
    assert data["validation"]["calculated_total"] == 6500
    assert data["validation"]["validation_status"] == "valid"


def test_07_short_input_rejected():
    response = client.post(
        "/api/receipts/extract",
        json={"text": "short"},
    )

    assert response.status_code == 422


def test_08_upstream_failure(monkeypatch):
    def failed_extraction(text: str):
        raise ValueError("No usable extraction")

    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        failed_extraction,
    )

    response = client.post(
        "/api/receipts/extract",
        json={"text": "Sample ATM receipt text"},
    )

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "AI extraction service failed"
    )
