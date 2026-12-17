
from fastapi.testclient import TestClient
from httpx import Request, Response
from openai import (
    APIConnectionError,
    APITimeoutError,
    OpenAIError,
    RateLimitError,
)

from backend.app import extraction
from backend.app.main import app
from backend.app.schemas import (
    DenominationItem,
    ReceiptExtraction,
)

client = TestClient(app)

RECEIPT_URL = "/api/receipts/extract"

SAMPLE_TEXT = (
    "ATM-001 replenished with 25 notes "
    "of CAD 100. Total CAD 2500."
)


def fake_extract_receipt(text: str) -> ReceiptExtraction:
    assert text == SAMPLE_TEXT

    return ReceiptExtraction(
        atm_id="ATM-001",
        date="2026-12-15",
        currency="CAD",
        denominations=[
            DenominationItem(value=100, count=25)
        ],
        reported_total=2500,
    )


def test_01_receipt_success(monkeypatch):
    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        fake_extract_receipt,
    )

    response = client.post(
        RECEIPT_URL,
        json={"text": SAMPLE_TEXT},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["extraction"]["atm_id"] == "ATM-001"
    assert data["validation"]["calculated_total"] == 2500
    assert data["validation"]["validation_status"] == "valid"


def test_02_receipt_invalid_request():
    response = client.post(
        RECEIPT_URL,
        json={"text": "short"},
    )

    assert response.status_code == 422


def test_03_receipt_invalid_llm_output(monkeypatch):
    def fake_failure(text: str):
        raise ValueError("No usable extraction")

    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        fake_failure,
    )

    response = client.post(
        RECEIPT_URL,
        json={"text": SAMPLE_TEXT},
    )

    assert response.status_code == 502
    assert response.json()["error_code"] == (
        "LLM_INVALID_OUTPUT"
    )


def test_04_receipt_generic_openai_error(monkeypatch):
    def fake_failure(text: str):
        raise OpenAIError("Unexpected OpenAI service failure")

    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        fake_failure,
    )

    response = client.post(
        RECEIPT_URL,
        json={"text": SAMPLE_TEXT},
    )

    assert response.status_code == 502

    data = response.json()

    assert data["error_code"] == "LLM_UPSTREAM_ERROR"
    assert data["message"] == "AI extraction service failed."


def test_05_receipt_connection_failure(monkeypatch):
    def fake_failure(text: str):
        request = Request(
            "POST",
            "https://api.openai.com/v1/responses",
        )
        raise APIConnectionError(request=request)

    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        fake_failure,
    )

    response = client.post(
        RECEIPT_URL,
        json={"text": SAMPLE_TEXT},
    )

    assert response.status_code == 502
    assert response.json()["error_code"] == (
        "LLM_CONNECTION_ERROR"
    )


def test_06_receipt_rate_limit(monkeypatch):
    def fake_rate_limit(text: str):
        request = Request(
            "POST",
            "https://api.openai.com/v1/responses",
        )

        upstream_response = Response(
            status_code=429,
            request=request,
        )

        raise RateLimitError(
            "Rate limit exceeded",
            response=upstream_response,
            body=None,
        )

    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        fake_rate_limit,
    )

    response = client.post(
        RECEIPT_URL,
        json={"text": SAMPLE_TEXT},
    )

    assert response.status_code == 503
    assert response.json()["error_code"] == (
        "LLM_RATE_LIMIT"
    )


def test_07_receipt_timeout(monkeypatch):
    def fake_timeout(text: str):
        request = Request(
            "POST",
            "https://api.openai.com/v1/responses",
        )
        raise APITimeoutError(request=request)

    monkeypatch.setattr(
        extraction,
        "extract_receipt",
        fake_timeout,
    )

    response = client.post(
        RECEIPT_URL,
        json={"text": SAMPLE_TEXT},
    )

    assert response.status_code == 504
    assert response.json()["error_code"] == (
        "LLM_TIMEOUT"
    )
