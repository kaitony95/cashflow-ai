# CashFlow AI — ATM Cash Load Processing Workflow

## Document information

| Field | Details |
|---|---|
| Project | CashFlow AI |
| Workflow | ATM Cash Load Processing |
| Document version | 1.0 |
| Application version | 0.2.0 (prototype) |
| Stack | n8n, Python, FastAPI, Pydantic, Docker |
| Environment | Local development on Windows |
| Deployment status | Prototype — not approved for production financial data |
| Maintainer | Project developer |
| Document date | 2026-12-10 |

## 1. Overview

CashFlow AI processes structured ATM cash-load requests. An HTTP client sends the ATM ID, banknote denomination, bill count, and currency to an n8n webhook. n8n standardizes the incoming fields and performs preliminary screening. Valid-looking requests are sent to a Python FastAPI service, which applies stricter input validation and calculates the cash total. n8n then returns the API response to the original caller.

**Current scope:** One denomination per request, structured JSON input, local execution, and no database persistence. Receipt scanning, multi-denomination cash loads, reconciliation, and audit history are planned but are not implemented in this workflow.

### Business objective

- Reduce repeated manual calculations for ATM replenishment records.
- Establish consistent input and output formats.
- Reject incorrect inputs instead of producing misleading financial totals.
- Demonstrate an extensible integration between n8n and a Python backend.

## 2. Architecture

```mermaid
flowchart TD
    A[HTTP client / Postman / PowerShell] --> B[n8n Webhook]
    B --> C[Normalize ATM Input]
    C --> D{Check ATM Input}
    D -->|False| E[Create Validation Error]
    E --> F[Return Validation Error — 400]
    D -->|True| G[Calculate Cash via FastAPI]
    G --> H{Check FastAPI Response}
    H -->|200| I[Return Success — 200]
    H -->|Other status| J[Return Backend Error]
```

### Components

| Component | Technology | Responsibility |
|---|---|---|
| Client | Postman or PowerShell | Sends JSON over HTTP and receives a response |
| Orchestrator | n8n in Docker | Receives, maps, routes, and responds to requests |
| Calculation service | Python + FastAPI + Pydantic | Authoritative request validation and arithmetic |
| Database | PostgreSQL in Docker | Available in the development environment, **not used by this workflow** |

### Network addresses

| Purpose | Address | Notes |
|---|---|---|
| n8n dashboard | `http://localhost:5678` | Local browser |
| Webhook test URL | `http://localhost:5678/webhook-test/cashflow/cash-load` | Requires test listener |
| Webhook production-mode URL | `http://localhost:5678/webhook/cashflow/cash-load` | Requires published/active workflow |
| FastAPI docs | `http://localhost:8000/docs` | Browser on Windows host |
| FastAPI endpoint from n8n | `http://host.docker.internal:8000/api/cash-loads/calculate` | Docker container calling Windows host |

> The word *production* in n8n's webhook URL refers to its activated webhook mode. It does **not** mean this prototype is safe for internet-facing production use.

## 3. API contract

### Incoming webhook request

**Method:** `POST`  
**Content type:** `application/json`

```json
{
  "atm_id": "ATM-001",
  "denomination": 100,
  "bill_count": 25,
  "currency": "CAD"
}
```

| Field | Type | Required | Constraint |
|---|---|---|---|
| `atm_id` | String | Yes | Nonempty; backend requires prefix `ATM-` and an identifier after it |
| `denomination` | Integer | Yes | Backend allows `5`, `10`, `20`, `50`, `100` |
| `bill_count` | Integer | Yes | Backend requires 1–10,000 |
| `currency` | String | Yes | Currently only `CAD` |

The n8n preliminary check requires a nonempty ATM ID, positive denomination and bill count, and CAD currency. FastAPI independently performs stricter validation. Any values mapped by the Edit Fields node must retain the intended JSON types.

### Calculation

`cash_total = denomination × bill_count`

The prototype uses whole-dollar CAD denominations and returns an integer total. It does not determine the balance in an ATM or perform accounting reconciliation.

### Successful response

**HTTP 200**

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

### Preliminary validation response

**HTTP 400**

```json
{
  "validation_status": "invalid",
  "message": "ATM input failed preliminary validation"
}
```

### Backend validation response

**HTTP 422** for inputs that pass the preliminary n8n check but violate the FastAPI schema (for example, denomination `123` or ATM ID `INVALID-001`). The FastAPI response generally contains a `detail` array describing the validation errors.

Example *illustrative* shape (the precise message depends on the installed Pydantic version):

```json
{
  "detail": [
    {
      "type": "literal_error",
      "loc": ["body", "denomination"],
      "msg": "Input should be 5, 10, 20, 50 or 100"
    }
  ]
}
```

To propagate this response to Postman, the n8n HTTP Request node must not stop execution on non-2xx status codes, and the response node must explicitly return the backend status and body.

## 4. n8n node configuration

The final workflow has **nine nodes** across its successful, preliminary-error, and backend-error branches.

### Node 1 — Webhook

- **Node type:** Webhook
- **Method:** `POST`
- **Path:** `cashflow/cash-load`
- **Authentication:** None (**local tutorial only**)
- **Respond:** `Using 'Respond to Webhook' Node`

In test mode, click **Listen for Test Event** (or the equivalent test-execution control) before sending the request. Re-arm the listener for additional test requests as needed.

### Node 2 — Normalize ATM Input

- **Node type:** Edit Fields (Set)
- **Mode:** Manual Mapping
- **Include Other Input Fields:** Off

| Output field | Type | Expression |
|---|---|---|
| `atm_id` | String | `{{ $json.body.atm_id }}` |
| `denomination` | Number | `{{ $json.body.denomination }}` |
| `bill_count` | Number | `{{ $json.body.bill_count }}` |
| `currency` | String | `{{ $json.body.currency }}` |

Expected normalized item:

```json
{
  "atm_id": "ATM-001",
  "denomination": 100,
  "bill_count": 25,
  "currency": "CAD"
}
```

### Node 3 — Check ATM Input

- **Node type:** IF
- **Condition combination:** AND

| Expression | Type / operator | Expected value |
|---|---|---|
| `{{ $json.atm_id }}` | String → is not empty | — |
| `{{ $json.bill_count }}` | Number → greater than | `0` |
| `{{ $json.denomination }}` | Number → greater than | `0` |
| `{{ $json.currency }}` | String → equals | `CAD` |

- **True branch:** Calculate Cash via FastAPI.
- **False branch:** Create Validation Error.

### Node 4A — Calculate Cash via FastAPI

- **Node type:** HTTP Request
- **Method:** `POST`
- **URL:** `http://host.docker.internal:8000/api/cash-loads/calculate`
- **Authentication:** None (**local tutorial only**)
- **Send Body:** On
- **Body Content Type:** JSON
- **Specify Body:** Using Fields Below

| Request field | Expression |
|---|---|
| `atm_id` | `{{ $json.atm_id }}` |
| `denomination` | `{{ $json.denomination }}` |
| `bill_count` | `{{ $json.bill_count }}` |
| `currency` | `{{ $json.currency }}` |

Under the **Response** options:

- Enable **Include Response Headers and Status** (some versions call this **Include Response Headers and Status Code**).
- Enable **Never Error** (wording may vary by n8n version).

With these options, expect output containing `body`, `headers`, and `statusCode`. For a valid request, `statusCode` should be `200`. For an invalid backend request, it should be `422` rather than causing the node to stop.

**Note:** `Never Error` does not prevent network errors such as connection refusal or timeouts.

### Node 5A — Check FastAPI Response

- **Node type:** IF
- **Condition:** `{{ $json.statusCode }}` (Number) **equals** `200`
- **True branch:** Return Success.
- **False branch:** Return Backend Error.

This assumes the HTTP Request node includes the response status in its output.

### Node 6A — Return Success

- **Node type:** Respond to Webhook
- **Respond With:** JSON
- **Response Body:** Expression `{{ $json.body }}`
- **Response Code:** `200`

The response body should be the successful FastAPI JSON object, not the wrapper containing n8n response headers and status.

### Node 6B — Return Backend Error

- **Node type:** Respond to Webhook
- **Respond With:** JSON
- **Response Body:** Expression `{{ $json.body }}`
- **Response Code:** Expression `{{ $json.statusCode }}`

This passes expected FastAPI validation errors (HTTP 422) to the caller. **For a production system**, whitelist expected status codes, avoid exposing internal 5xx error details, and define a safe 502/503 response for infrastructure failures.

### Node 4B — Create Validation Error

- **Node type:** Edit Fields (Set)
- **Mode:** Manual Mapping
- **Include Other Input Fields:** Off

| Field | Type | Value |
|---|---|---|
| `validation_status` | String | `invalid` |
| `message` | String | `ATM input failed preliminary validation` |

### Node 5B — Return Validation Error

- **Node type:** Respond to Webhook
- **Respond With:** First Incoming Item
- **Response Code:** `400`

## 5. Python backend

The FastAPI application defines the authoritative schema and calculation in `backend/app/main.py`.

Relevant implementation:

```python
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="CashFlow AI API", version="0.2.0")

class CashLoadRequest(BaseModel):
    atm_id: str = Field(min_length=1)
    denomination: Literal[5, 10, 20, 50, 100]
    bill_count: int = Field(gt=0, le=10000, strict=True)
    currency: Literal["CAD"]

    @field_validator("atm_id")
    @classmethod
    def validate_atm_id(cls, value: str) -> str:
        value = value.strip()
        if not value.startswith("ATM-") or len(value) <= 4:
            raise ValueError("ATM ID must begin with ATM- and include an identifier")
        return value

class CashLoadResponse(BaseModel):
    atm_id: str
    currency: str
    denomination: int
    bill_count: int
    cash_total: int
    validation_status: str

@app.post("/api/cash-loads/calculate", response_model=CashLoadResponse)
def calculate_cash_load(data: CashLoadRequest):
    return CashLoadResponse(
        atm_id=data.atm_id,
        currency=data.currency,
        denomination=data.denomination,
        bill_count=data.bill_count,
        cash_total=data.denomination * data.bill_count,
        validation_status="valid",
    )
```

Keep the existing Day 1 root and health endpoints in your actual application. This excerpt focuses on the cash calculation endpoint.

## 6. Running locally

### Prerequisites

- Python environment and dependencies from Day 1.
- Docker Desktop with the `postgres` and `n8n` services configured.
- Exported n8n workflow imported into the local n8n instance.
- Local `.env` configuration (do not commit secrets).

### Start services

Open PowerShell in the `cashflow-ai` repository root:

```powershell
docker compose up -d
```

Activate the environment and run FastAPI in another terminal:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

The `0.0.0.0` host binding allows n8n in Docker to reach FastAPI through `host.docker.internal`. Restrict access with your local firewall; this API is unauthenticated.

Verify FastAPI:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Verify n8n at `http://localhost:5678` and open the workflow. To test with the `/webhook-test/` URL, enable the test listener. For the `/webhook/` URL, publish/activate the workflow as required by your n8n version.

### Send a request

```powershell
$body = @{
    atm_id = "ATM-001"
    denomination = 100
    bill_count = 25
    currency = "CAD"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://localhost:5678/webhook-test/cashflow/cash-load" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

Expected result: HTTP 200 with `cash_total` equal to `2500`.

### Stop services

Stop Uvicorn with `Ctrl+C` and run:

```powershell
docker compose down
```

Do not append `-v` unless you intend to delete persistent Docker volumes.

## 7. Testing

### Test environment

| Component | Setup |
|---|---|
| Client | Postman or PowerShell |
| Operating system | Windows |
| Orchestrator | n8n in Docker |
| Calculation API | Python FastAPI on Windows host |
| Database | PostgreSQL available, not used by this workflow |

### Test cases

Record observed results after testing; do not mark a case as passed based only on the documented expected behavior.

| Test ID | Scenario | ATM ID | Denomination | Bill Count | Currency | Expected HTTP Status at Webhook | Expected Result | Actual Result | Status |
|---|---|---|---:|---:|---|---|---|---|---|
| TC01 | Valid cash load | ATM-001 | 100 | 25 | CAD | 200 | `cash_total = 2500` | [HTTP Response](images/day2-tc01-http_response.png) [n8n Result](images/day2-tc01-n8n_result.png) | Pass |
| TC02 | Negative bill count | ATM-001 | 100 | -5 | CAD | 400 | Preliminary validation error | [HTTP Response](images/day2-tc02-http_response.png) [n8n Result](images/day2-tc02-n8n_result.png) | Pass |
| TC03 | Another valid cash load | ATM-002 | 50 | 40 | CAD | 200 | `cash_total = 2000` | [HTTP Response](images/day2-tc03-http_response.png) [n8n Result](images/day2-tc03-n8n_result.png) | Pass |
| TC04 | Invalid denomination | ATM-003 | 123 | 10 | CAD | 422 | FastAPI validation error passed through n8n | [HTTP Response](images/day2-tc04-http_response.png) [n8n Result](images/day2-tc04-n8n_result.png) | Pass |
| TC05 | Empty ATM ID | *(empty string)* | 100 | 25 | CAD | 400 | Preliminary validation error | [HTTP Response](images/day2-tc05-http_response.png) [n8n Result](images/day2-tc05-n8n_result.png) | Pass |
| TC06 | Invalid ATM ID format | INVALID-001 | 100 | 25 | CAD | 422 | FastAPI validation error passed through n8n | [HTTP Response](images/day2-tc06-http_response.png) [n8n Result](images/day2-tc06-n8n_result.png) | Pass |
| TC07 | Invalid currency | ATM-001 | 100 | 25 | USD | 400 | Preliminary validation error | [HTTP Response](images/day2-tc07-http_response.png) [n8n Result](images/day2-tc07-n8n_result.png) | Pass |
| TC08 | Zero bill count | ATM-001 | 100 | 0 | CAD | 400 | Preliminary validation error | [HTTP Response](images/day2-tc08-http_response.png) [n8n Result](images/day2-tc08-n8n_result.png) | Pass |

**Test note:** TC04 and TC06 expect HTTP 422 *at the webhook* only when the HTTP Request node has **Never Error** and **Include Response Headers and Status** enabled, and the backend-error response node sends the received body and status code. Without this handling, n8n may fail the execution and return an HTTP 500 response.

### Test procedure

1. Start FastAPI and n8n.
2. Open the workflow and arm the test webhook, or use the published webhook URL.
3. Submit a test JSON body from Postman or PowerShell.
4. Inspect which n8n branch executed.
5. Inspect the status and response body at the caller.
6. Record **Actual Result**, **Status**, test date, and execution ID.
7. Repeat for the next case, re-arming the test listener when required.

Suggested statuses: `Pass`, `Fail`, `Not Run`, `Blocked`.

### Sample request for TC04

```json
{
  "atm_id": "ATM-003",
  "denomination": 123,
  "bill_count": 10,
  "currency": "CAD"
}
```

Expected outcome: FastAPI rejects the denomination, n8n follows the backend-error branch, and Postman receives HTTP 422 with validation details.

### Backend unit tests

Run from the repository root:

```powershell
python -m pytest backend/tests -v
```

Unit tests should cover normal calculation, negative counts, invalid denomination, and invalid ATM ID. API unit tests and end-to-end webhook tests are separate; success in one does not prove the other works.

## 8. Evidence and screenshots

Capture these after running the workflow:

| Suggested file | What it should demonstrate |
|---|---|
| `docs/images/day2-workflow-overview.png` | Full n8n workflow and both validation branches |
| `docs/images/day2-success.png` | Valid request, successful path, returned total |
| `docs/images/day2-preliminary-validation.png` | Negative bill count handled by preliminary IF branch |
| `docs/images/day2-backend-validation.png` | Invalid denomination handled as HTTP 422 without workflow failure |

Add image links only after the screenshots exist. Do not expose credentials, authorization headers, internal tokens, personal data, or customer documents in screenshots or workflow exports.

## 9. Troubleshooting

| Symptom | Likely cause | Check / resolution |
|---|---|---|
| `No Respond to Webhook node found in the workflow` | Webhook is configured for a Respond node that does not exist or is not connected | Add and connect response nodes; use `Immediately` only for early webhook-only tests |
| Test webhook returns 404 | Test listener not armed, or path mismatch | Click **Listen for Test Event** and copy the node's Test URL |
| FastAPI connection refused | FastAPI stopped or inaccessible from n8n container | Check Uvicorn, `0.0.0.0` binding, Windows firewall, and `host.docker.internal` |
| Postman receives 500 for TC04 | HTTP Request stops on FastAPI 422 before responding | Enable full response and Never Error; add backend-status routing and response |
| `statusCode` is missing | HTTP Request returns only response body | Enable response headers/status in HTTP Request options |
| Unexpected JSON structure | Using `$json` at the wrong stage | Webhook payload is `$json.body`; normalized input is `$json.atm_id`, etc. |
| Response contains `body`, `headers`, and `statusCode` | Respond node returns the entire HTTP Request item | Return `{{ $json.body }}` for the response body |
| n8n returns an immediate acknowledgment | Webhook Respond mode is `Immediately` | Change to `Using 'Respond to Webhook' Node` |
| Timeout or unhandled network error | FastAPI unavailable or slow | Add bounded timeout and an explicit failure-handling branch before public deployment |

## 10. Security and limitations

- The webhook and FastAPI endpoint have **no authentication** and should remain local.
- The system processes structured JSON only, not scanned receipts or PDFs.
- One denomination per request; no multi-denomination aggregation.
- No stored cash transactions, duplicate detection, or historical audit trail.
- No independent verification against a registered ATM list.
- n8n preliminary validation is intentionally weaker than backend validation.
- Automatic numeric coercion in n8n field mapping should not be trusted as a substitute for strict JSON schema validation.
- The backend-error branch is primarily designed to demonstrate propagation of expected validation errors; a production service needs safe handling of backend 5xx errors and network failures.
- No retry, rate limiting, monitoring, request authorization, or secure external deployment has been implemented.
- This example does not implement accounting entries, ATM settlement, or cash reconciliation.

## 11. Next steps

1. Add strict validation of incoming JSON types before any conversions.
2. Add consistent handling of HTTP 422, 5xx, and network timeouts.
3. Introduce multi-denomination requests and deterministic cash calculations.
4. Add PostgreSQL tables and migrations for cash loads and transaction history.
5. Implement idempotency, audit events, and human review.
6. Add OCR/vision extraction for synthetic ATM receipt images.
7. Add authentication, logging, evaluations, and a deployment runbook.

## 12. Repository references

| Artifact | Path |
|---|---|
| Python API | `backend/app/main.py` |
| API tests | `backend/tests/` |
| Exported n8n workflow | `n8n-workflows/day2-cash-load-processing.json` |
| Compose configuration | `docker-compose.yml` |
| Development environment example | `.env.example` |
| Documentation | `docs/day2-workflow.md` |

This document is an implementation and verification guide. Test results and screenshots must be populated from actual executions before representing the workflow as a completed portfolio deliverable.
