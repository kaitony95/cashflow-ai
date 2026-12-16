from backend.app.schemas import (
    DenominationItem,
    ReceiptExtraction,
)
from backend.app.validation import validate_receipt


def make_receipt(reported_total=6500):
    return ReceiptExtraction(
        atm_id="ATM-001",
        date="2026-12-15",
        currency="CAD",
        denominations=[
            DenominationItem(value=100, count=25),
            DenominationItem(value=50, count=40),
            DenominationItem(value=20, count=100),
        ],
        reported_total=reported_total,
    )


def test_01_valid_receipt():
    result = validate_receipt(make_receipt())

    assert result.calculated_total == 6500
    assert result.totals_match is True
    assert result.validation_status == "valid"
    assert result.issues == []


def test_02_total_mismatch():
    result = validate_receipt(
        make_receipt(reported_total=7000)
    )

    assert result.calculated_total == 6500
    assert result.totals_match is False
    assert result.validation_status == "review_required"


def test_03_missing_atm_id():
    receipt = make_receipt()
    receipt.atm_id = None

    result = validate_receipt(receipt)

    assert result.validation_status == "review_required"
    assert "Missing ATM ID" in result.issues


def test_04_invalid_denomination():
    receipt = make_receipt()
    receipt.denominations = [
        DenominationItem(value=123, count=10)
    ]

    result = validate_receipt(receipt)

    assert result.validation_status == "review_required"
    assert "Unsupported denomination: 123" in result.issues


def test_05_missing_reported_total():
    result = validate_receipt(
        make_receipt(reported_total=None)
    )

    assert result.totals_match is None
    assert result.validation_status == "review_required"
    assert "Missing reported total" in result.issues
