from pydantic import BaseModel

from backend.app.schemas import ReceiptExtraction

ALLOWED_DENOMINATIONS = {5, 10, 20, 50, 100}


class ValidationResult(BaseModel):
    calculated_total: int | None
    reported_total: int | None
    totals_match: bool | None
    validation_status: str
    issues: list[str]


def validate_receipt(
    receipt: ReceiptExtraction,
) -> ValidationResult:

    issues: list[str] = []

    if not receipt.atm_id:
        issues.append("Missing ATM ID")
    elif not receipt.atm_id.startswith("ATM-"):
        issues.append("Invalid ATM ID format")
    elif len(receipt.atm_id) <= 4:
        issues.append("Incomplete ATM ID")

    if not receipt.date:
        issues.append("Missing receipt date")

    if not receipt.currency:
        issues.append("Missing currency")
    elif receipt.currency != "CAD":
        issues.append("Unsupported currency")

    if not receipt.denominations:
        issues.append("No banknote denominations found")

    seen: set[int] = set()
    calculated_total = 0

    for item in receipt.denominations:
        if item.value not in ALLOWED_DENOMINATIONS:
            issues.append(
                f"Unsupported denomination: {item.value}"
            )

        if item.count <= 0:
            issues.append(
                f"Invalid bill count for {item.value}"
            )

        if item.value in seen:
            issues.append(
                f"Duplicate denomination: {item.value}"
            )

        seen.add(item.value)

        calculated_total += item.value * item.count

    if receipt.reported_total is None:
        issues.append("Missing reported total")
        totals_match = None
    else:
        totals_match = (
            calculated_total == receipt.reported_total
        )

        if not totals_match:
            issues.append(
                "Reported total does not match calculated total"
            )

    if not receipt.denominations:
        final_total = None
    else:
        final_total = calculated_total

    return ValidationResult(
        calculated_total=final_total,
        reported_total=receipt.reported_total,
        totals_match=totals_match,
        validation_status=(
            "review_required" if issues else "valid"
        ),
        issues=issues,
    )
