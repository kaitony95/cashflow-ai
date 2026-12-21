# Day 5 — PostgreSQL Persistence

## Overview

CashFlow AI now uses PostgreSQL to persist
structured ATM cash replenishment records.

## Business Objective

Maintain historical records of ATM cash loads
for retrieval, financial reconciliation,
and future reporting.

## Technology Stack

- PostgreSQL
- SQLAlchemy 2.x
- psycopg 3
- Alembic
- FastAPI
- pytest

## Database Entities

### ATMs
Stores ATM terminal identifiers.

### Receipts
Stores cash replenishment receipts,
their totals and validation status.

### Receipt Items
Stores denomination-level data for receipts.

### Audit Logs
Stores basic processing events.

## ERD

```mermaid
erDiagram
    ATMS ||--o{ RECEIPTS : has
    RECEIPTS ||--o{ RECEIPT_ITEMS : contains
    RECEIPTS ||--o{ AUDIT_LOGS : records
```

## Database Operations

- Create ATM if the terminal is not registered.
- Store a structured receipt.
- Store denomination items.
- Record an audit event.
- Retrieve receipt by ID.
- Retrieve receipts by ATM.

## API Endpoints

| Method | Endpoint | Result |
|---|---|---|
| POST | /api/receipts/store | [HTTP Response](images/day5-store_receipt.png) |
| GET | /api/receipts/{receipt_id} | [HTTP Response](images/day5-get_receipt.png) |
| GET | /api/atms/{atm_id}/receipts | [HTTP Response](images/day5-get_atm_receipts.png) |

## Database Migrations

Alembic manages database schema versions.

Commands:

    python -m alembic upgrade head
    python -m alembic current

## Testing

Command:

    python -m pytest backend/tests -v

### Results

- Total tests: 27
- Passed: 27
- Failed: 0
- Test date: 21 December 2026

[Result](images/day5-automated_test.png)

## Known Limitations

- No receipt idempotency yet.
- No authentication or authorization.
- No production-ready concurrency handling.
- No automated LLM-to-database pipeline yet.
- Audit events cover receipt creation only.
- No pagination on receipt history.
- Database constraints need further hardening.

## Next Steps

Day 6 will address:
- Duplicate receipt detection.
- Receipt hashing and unique constraints.
- Additional input validation.
- Error handling and safe retries.
