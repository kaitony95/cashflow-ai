from pydantic import BaseModel

from backend.app import extraction
from backend.app.schemas import ReceiptExtraction
from backend.app.validation import (
    ValidationResult,
    validate_receipt,
)


class ProcessingResult(BaseModel):
    extraction: ReceiptExtraction
    validation: ValidationResult


def process_receipt(text: str) -> ProcessingResult:
    extracted = extraction.extract_receipt(text)
    validated = validate_receipt(extracted)

    return ProcessingResult(
        extraction=extracted,
        validation=validated,
    )
