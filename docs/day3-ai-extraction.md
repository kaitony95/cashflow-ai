# Day 3 — AI Receipt Extraction

## Overview

CashFlow AI now supports extracting structured
financial information from unstructured ATM
receipt text using an LLM API.

## Business Objective

Reduce manual data-entry work by extracting
ATM identification, currency, dates, banknote
denominations, quantities, and reported totals.

## Architecture

1. Receive raw receipt text.
2. Extract structured fields using an LLM.
3. Parse output into a Pydantic schema.
4. Independently calculate cash totals.
5. Check business validation rules.
6. Return validated data or review requirements.

## Technology Stack

- Python
- FastAPI
- Pydantic
- OpenAI Responses API
- pytest

## API

POST `/api/receipts/extract`

### Request

```json
{
  "text": "Terminal: ATM-001\n100 Dollar Bills: 25..."
}
```

### Response

The endpoint returns:

- extraction: fields extracted by the model
- validation: calculated total, comparison and issues

## Testing

Record the results of:

- AI01: Standard receipt
- AI02: Alternative receipt layout
- AI03: Total mismatch
- Unit tests for financial validation
- Mocked API tests

## Limitations

- Text-only extraction
- No scanned image OCR
- No database persistence
- No duplicate detection
- No registered ATM verification
- No human approval interface
- Limited extraction evaluation dataset

## Planned Improvements

- PDF and image ingestion
- Larger ground-truth test dataset
- PostgreSQL persistence
- Human review queue
- n8n workflow integration
