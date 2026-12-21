# CashFlow AI — Intelligent ATM Cash Processing & Automation

**Python | FastAPI | n8n | OpenAI API | PostgreSQL | Docker**

CashFlow AI is a portfolio project demonstrating how Python, AI-powered document extraction, and workflow automation can be used to streamline financial operations.

The project simulates an ATM cash replenishment process in which staff submit cash-load information or receipt text. The system validates the information, calculates cash totals, and identifies discrepancies requiring manual review.

**Project Status:** Prototype — Day 5 development

---

## 1. Business Problem

ATM operators need to track cash loaded into individual ATM machines.

A typical cash replenishment process may involve:

1. Staff loading banknotes into ATMs.
2. Recording the number of bills by denomination.
3. Calculating total cash amounts.
4. Manually entering information into internal systems.
5. Reviewing records for errors and inconsistencies.

Manual processing can introduce data-entry mistakes, calculation errors, and unnecessary administrative work.

### Proposed Solution

CashFlow AI aims to automate this process by combining:

- AI-powered receipt information extraction.
- Structured data validation.
- Automated financial calculations.
- Workflow orchestration using n8n.
- Database storage and historical reporting.
- Human review of inconsistent records.

Some of these capabilities are planned for later development and are not part of the current prototype.

---

## 2. Current Features

### Day 1 — Development Environment

- Python virtual environment and dependency management.
- FastAPI backend with health-check endpoint.
- PostgreSQL and n8n running through Docker Compose.
- Git repository and development documentation.
- Automated endpoint testing with pytest.

### Day 2 — ATM Cash Load Processing

Implemented a workflow connecting n8n with a custom Python API.

**Features:**

- HTTP webhook accepting structured ATM cash-load data.
- Input normalization using n8n Edit Fields.
- Preliminary validation using conditional workflow logic.
- FastAPI cash-total calculation.
- Structured HTTP success and validation-error responses.
- Automated tests covering valid and invalid inputs.

**Example input:**

```json
{
  "atm_id": "ATM-001",
  "denomination": 100,
  "bill_count": 25,
  "currency": "CAD"
}
```

**Example output:**

```json
{
  "atm_id": "ATM-001",
  "currency": "CAD",
  "denomination": 100,
  "bill_count": 25,
  "cash_total": 2500,
  "validation_status": "valid"
}
```

The calculation endpoint processes one banknote denomination per request.

### Day 3 — AI Receipt Extraction & Validation

Adds AI-powered extraction of structured financial information from unstructured receipt text.

**Features:**

- OpenAI API integration using Structured Outputs.
- Pydantic models for extracted receipt information.
- Multi-denomination receipt extraction.
- Independent calculation of cash totals.
- Comparison against the amount reported on the receipt.
- Detection of missing or inconsistent information.
- FastAPI endpoint for AI receipt extraction.
- Mocked API tests and financial validation unit tests.

**Example receipt:**

```text
ATM CASH REPLENISHMENT RECEIPT

Terminal: ATM-001
Date: 2026-12-15
Currency: CAD

Cash Loaded:
100 Dollar Bills: 25
50 Dollar Bills: 40
20 Dollar Bills: 100

Reported Total: CAD 6,500
```

**Example extraction and validation response:**

```json
{
  "extraction": {
    "atm_id": "ATM-001",
    "date": "2026-12-15",
    "currency": "CAD",
    "denominations": [
      {"value": 100, "count": 25},
      {"value": 50, "count": 40},
      {"value": 20, "count": 100}
    ],
    "reported_total": 6500
  },
  "validation": {
    "calculated_total": 6500,
    "reported_total": 6500,
    "validation_status": "valid",
    "issues": []
  }
}
```

The LLM extracts the data, while Python independently validates the financial amounts.

A receipt with inconsistent totals is marked `review_required`.


### Day 4 — FastAPI Hardening & Refactoring

Improved the maintainability and reliability of
the CashFlow AI backend.

**Improvements:**
- Organized API endpoints using FastAPI APIRouter.
- Separated HTTP routing from business logic.
- Standardized upstream error responses.
- Added explicit handling for AI service timeouts.
- Added automated API failure-path tests.
- Verified backward compatibility with Day 2 endpoints.
- Improved Swagger/OpenAPI documentation.

**API Error Handling:**

| HTTP Status | Description |
|---|---|
| 200 | Successful API processing |
| 422 | Invalid request |
| 502 | AI upstream failure |
| 503 | AI service unavailable |
| 504 | AI upstream timeout |

Business validation failures are returned in
the validation result and may still use HTTP 200.


### Day 5 — PostgreSQL Persistence

Added relational database persistence for ATM
cash replenishment records.

**Features:**

- PostgreSQL integration with SQLAlchemy.
- Relational models for ATMs, receipts,
  denomination items and audit logs.
- Database schema migrations using Alembic.
- Receipt insert and query operations.
- Dedicated persistence API endpoints.
- Automated tests against a separate test database.

**Documentation:**

[Day 5 Database Design](docs/day5-database-design.md)


## Demo Screenshots

### AI-Powered Receipt Extraction

The system extracts ATM cash-load information from
unstructured receipt text and converts it into
structured JSON.

![AI Receipt Extraction](docs/images/day3-extraction-success.png)

### Financial Discrepancy Detection

Python independently calculates cash totals and
flags discrepancies requiring manual review.

![Financial Discrepancy Detection](docs/images/day3-discrepancy-detection.png)

### Technical Evidence

Additional screenshots:

- [FastAPI API Documentation](docs/images/day3-fastapi-docs.png)
- [Automated Test Results](docs/images/day3-pytest-results.png)

---

## 3. Technology Stack

| Category | Technology | Purpose |
|---|---|---|
| Programming | Python | Backend development and business logic |
| API Framework | FastAPI | HTTP API endpoints |
| Data Validation | Pydantic | Request schemas and structured AI outputs |
| AI Integration | OpenAI Responses API | Receipt information extraction |
| Workflow Automation | n8n | Webhooks, conditional routing and API orchestration |
| Database | PostgreSQL | Planned financial-record persistence |
| Containerization | Docker Compose | Local PostgreSQL and n8n services |
| Testing | pytest, FastAPI TestClient | Automated tests |
| API Testing | Postman, PowerShell | Manual API and workflow testing |
| Version Control | Git, GitHub | Source control and documentation |

---

## 4. System Architecture

### Day 2 — Structured Cash Load Processing

```mermaid
flowchart TD
    A[HTTP Client] --> B[n8n Webhook]
    B --> C[Normalize Input]
    C --> D{Preliminary Validation}

    D -->|Valid| E[FastAPI Calculation Endpoint]
    E --> F{Backend Response}
    F -->|Success| G[Return HTTP 200]
    F -->|Validation Error| H[Return Backend Error]

    D -->|Invalid| I[Return HTTP 400]
```

### Day 3 — AI Receipt Extraction

```mermaid
flowchart TD
    A[Raw Receipt Text] --> B[FastAPI Extraction Endpoint]
    B --> C[OpenAI API]
    C --> D[Pydantic Structured Output]
    D --> E[Python Financial Validation]
    E --> F{Validation Result}

    F -->|Valid| G[Return Validated Data]
    F -->|Needs Review| H[Return Issues and Calculated Total]
```

The Day 2 cash-load workflow and Day 3 AI extraction endpoint are separate components at this stage.

A future workflow will connect receipt ingestion, extraction, validation, review, and persistence into one end-to-end system.

---

## 5. Project Structure

```text
cashflow-ai/
│
├── alembic/
│   ├── versions/
│
├── backend/
│   ├── app/
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── database.py
│   │   │   ├── models.py
│   │   │   └── repositories.py
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── cash_loads.py
│   │   │   ├── persistence.py
│   │   │   └── receipts.py
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── schemas.py
│   │   ├── extraction.py
│   │   ├── validation.py
│   │   └── processing.py
│   │
│   ├── tests/
│   │   ├── test_main.py
│   │   ├── test_cash_loads.py
│   │   ├── test_receipt_validation.py
│   │   ├── test_receipt_api.py
│   │   └── test_db_repositories.py
│   │
│   ├── scripts/
│   │   ├── check_openai_connection.py
│   │   ├── demo_receipt_extraction.py
│   │   ├── demo_processing.py
│   │   └── check_db_connection.py
│   │
│   └── requirements.txt
│
├── sample-data/
│   ├── receipt_001.txt
│   ├── receipt_002.txt
│   └── receipt_003.txt
│
├── n8n-workflows/
│   ├── day1-setup.json
│   └── day2-cash-load-processing.json
│
├── docs/
│   ├── images/
│   ├── day2-workflow.md
│   ├── day3-ai-extraction.md
│   ├── day4-test-results.md
│   └── day5-database-design.md
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## 6. Installation & Local Development

### Prerequisites

- Python 3.12 or newer
- Docker Desktop
- Docker Compose
- Git
- OpenAI API key for AI extraction

### Step 1 — Clone Repository

```powershell
git clone https://github.com/YOUR_USERNAME/cashflow-ai.git
cd cashflow-ai
```

Replace `YOUR_USERNAME` with your GitHub username.

### Step 2 — Create Virtual Environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3 — Install Dependencies

```powershell
python -m pip install -r backend/requirements.txt
```

### Step 4 — Configure Environment Variables

Copy the environment template:

```powershell
Copy-Item .env.example .env
```

Configure the following:

```dotenv
POSTGRES_USER=cashflow
POSTGRES_PASSWORD=your_secure_local_password
POSTGRES_DB=cashflow_db
POSTGRES_PORT=5432

OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-6-luna
```

Never commit `.env` or actual credentials.

### Step 5 — Start Docker Services

```powershell
docker compose up -d
```

Local services:

| Service | Address |
|---|---|
| n8n | http://localhost:5678 |
| PostgreSQL | localhost:5432 |

### Step 6 — Start FastAPI

```powershell
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

For local n8n-to-FastAPI communication from Docker Desktop, use a host binding accessible to the container and restrict network access accordingly.

FastAPI documentation:

http://localhost:8000/docs

---

## 7. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Health check |
| POST | `/api/cash-loads/calculate` | Calculate single-denomination cash total |
| POST | `/api/receipts/extract` | Extract receipt information using AI |

### Example: AI Receipt Extraction

**Request:**

```http
POST /api/receipts/extract
Content-Type: application/json
```

```json
{
  "text": "Terminal: ATM-001\nDate: 2026-12-15\nCurrency: CAD\n100 Dollar Bills: 25\n50 Dollar Bills: 40\n20 Dollar Bills: 100\nReported Total: CAD 6500"
}
```

**Response behavior:**

| HTTP Status | Meaning |
|---|---|
| 200 | Extraction completed; inspect `validation_status` |
| 422 | Request failed FastAPI input validation |
| 502 | Upstream AI extraction failed |

An HTTP 200 response does not necessarily mean the receipt is financially valid. Check whether `validation_status` is `valid` or `review_required`.

---

## 8. Testing

The project uses pytest for automated testing.

### Run All Tests

From the project root:

```powershell
python -m pytest backend/tests -v
```

### Verify Test Discovery

```powershell
python -m pytest backend/tests --collect-only -v
```

### Test Categories

| Category | Purpose |
|---|---|
| API tests | Verify endpoints and HTTP responses |
| Financial validation tests | Verify calculations and business rules |
| Mocked extraction tests | Test processing without external API calls |
| Live AI experiments | Evaluate actual extraction behavior using an LLM |

### Manual AI Extraction

```powershell
python -m backend.scripts.demo_receipt_extraction
```

### Manual Processing Pipeline

```powershell
python -m backend.scripts.demo_processing
```

The manual AI scripts require an OpenAI API key and may incur API usage charges.

### Day 2 Test Scenarios

- Valid cash load: 100 × 25 = 2500 CAD
- Invalid bill count
- Valid cash load: 50 × 40 = 2000 CAD
- Unsupported denomination
- Missing ATM ID
- Invalid ATM ID format
- Unsupported currency
- Zero bill count

### Day 3 Test Scenarios

- Correct multi-denomination receipt extraction
- Alternative receipt layout
- Reported-total discrepancy
- Missing receipt information
- Mocked AI service failure

Actual test results should be recorded in the relevant technical documentation.

---

## 9. Documentation

### Technical Documentation

- [Day 2 — n8n Cash Load Processing](docs/day2-workflow.md)
- [Day 3 — AI Receipt Extraction](docs/day3-ai-extraction.md)
- [Day 4 — FastAPI Hardening & Refactoring](docs/day4-test-results.md)
- [Day 5 — PostgreSQL Persistence](docs/day5-database-design.md)

### Workflow Exports

- `n8n-workflows/day1-setup.json`
- `n8n-workflows/day2-cash-load-processing.json`

### Additional Documentation (Planned)

- Database schema
- OCR processing architecture
- Human review workflow
- Deployment guide
- Evaluation and performance report

---

## 10. Current Limitations

CashFlow AI is currently a development prototype.

It does not yet support:

- Direct OCR from scanned receipt images or PDFs.
- Persistent cash-load records in PostgreSQL.
- Duplicate receipt detection and idempotent processing.
- A production-ready human review interface.
- Financial audit trails and reconciliation.
- Authentication and production access controls.
- Comprehensive monitoring and error recovery.

AI-generated extraction results can contain errors even when they conform to the expected JSON schema.

Therefore, this system should not be used to process real financial records without additional validation, security, and operational controls.

---

## 11. Development Roadmap

| Phase | Scope | Status |
|---|---|---|
| Day 1 | Development environment | Completed |
| Day 2 | Webhook and cash-load API automation | Completed |
| Day 3 | AI extraction and validation | Completed |
| Day 4 | Backend architecture and API improvements | Completed |
| Day 5 | PostgreSQL schema and persistence | Completed |
| Day 6 | Error handling, security and idempotency | Planned |
| Day 7 | End-to-end structured data pipeline | Planned |
| Day 8–14 | OCR, document processing, human review and reporting | Planned |

---

## 12. Portfolio Purpose

This project demonstrates practical experience in:

- Python backend development.
- REST API engineering.
- AI/LLM integration.
- Structured data extraction.
- Business process automation.
- n8n workflow orchestration.
- Financial data validation.
- Automated testing and mocking.
- Technical documentation.

It is designed as an independent engineering portfolio project inspired by common automation requirements in financial operations and business administration.

**The project is not affiliated with an ATM operator and uses synthetic sample data only.**

---

## License

No reuse license has been granted unless a license file is added to this repository.