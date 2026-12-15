# CashFlow AI — ATM Cash Load Processing Workflow

## Document Information

| Field | Details |
|---|---|
| Project | CashFlow AI |
| Workflow | ATM Cash Load Processing |
| Version | 0.2.0 (Development) |
| Technology | n8n, Python, FastAPI |
| Environment | Local Development |
| Status | Prototype |
| Author | Tony |
| Last Updated | 2026-12-02 |

## 1. Overview

This document explains the design, configuration,
execution, testing, and limitations of the CashFlow AI
ATM Cash Load Processing workflow.

The workflow accepts structured ATM cash-load data
through an HTTP webhook, performs preliminary
validation, sends valid requests to a Python FastAPI
service, and returns the calculated cash amount.

The objective is to demonstrate an automated
integration between n8n and a custom Python backend.

## 2. Business Problem

ATM operators need to record cash replenishment
information accurately.

A manual process may require staff to enter:

- ATM terminal identification
- Cash denomination
- Number of banknotes
- Currency
- Total cash amount

Manual entry can introduce calculation errors,
inconsistent records, and unnecessary administrative
work.

## 3. Proposed Solution

CashFlow AI automates the initial cash-load
calculation process.

The workflow:

1. Receives structured ATM cash-load information.
2. Extracts and standardizes the input fields.
3. Performs preliminary input validation.
4. Sends valid data to a Python API.
5. Calculates the total cash amount.
6. Returns a structured response.

### Expected Benefits

- Reduce manual cash-total calculations.
- Standardize input data.
- Detect basic invalid input.
- Provide a reusable foundation for receipt processing.

### Current Scope

This prototype processes one denomination per request.

It does not yet scan ATM receipts, store transactions
in a database, or reconcile financial records.

## 4. System Architecture

The application consists of an HTTP client,
an n8n workflow, and a Python FastAPI backend.

```mermaid
flowchart TD
    A[PowerShell HTTP Client] --> B[n8n Webhook]
    B --> C[Normalize ATM Input]
    C --> D{Basic input valid?}
    D -->|Yes| E[FastAPI Calculation Endpoint]
    E --> F[Return HTTP 200]
    D -->|No| G[Create Validation Error]
    G --> H[Return HTTP 400]
```

### Components

| Component | Technology | Responsibility |
|---|---|---|
| Client | PowerShell | Submit JSON requests |
| Orchestrator | n8n | Route and coordinate workflow |
| Backend | Python / FastAPI | Validate and calculate data |

### API Communication

n8n communicates with FastAPI through HTTP POST.

Local API URL:
`http://host.docker.internal:8000/api/cash-loads/calculate`

The hostname `host.docker.internal` allows the
n8n Docker container to reach FastAPI running
on the Windows host.

## 5. n8n Workflow Configuration

### Node 1: Webhook

**Type:** Webhook

**Purpose:** Receive ATM cash-load requests.

**Configuration:**
- HTTP Method: POST
- Path: cashflow/cash-load
- Authentication: None (local prototype)
- Respond: Using Respond to Webhook Node

**Test Endpoint:**
`http://localhost:5678/webhook-test/cashflow/cash-load`

**Production-mode Endpoint:**
`http://localhost:5678/webhook/cashflow/cash-load`

The production-mode URL only works when
the workflow is published or activated.

### Node 2: Normalize ATM Input

**Type:** Edit Fields (Set)

**Purpose:** Convert the incoming webhook body
into a consistent internal data structure.

| Output Field | Type | Expression |
|---|---|---|
| atm_id | String | `$json.body.atm_id` |
| denomination | Number | `$json.body.denomination` |
| bill_count | Number | `$json.body.bill_count` |
| currency | String | `$json.body.currency` |

Include Other Input Fields: Disabled.

### Node 3: Check ATM Input

**Type:** IF

**Purpose:** Perform preliminary validation.

Conditions combined with AND:

| Field | Condition |
|---|---|
| atm_id | Is not empty |
| bill_count | Greater than 0 |
| denomination | Greater than 0 |
| currency | Equals CAD |

True output: Continue to FastAPI.

False output: Return a validation error.

These checks do not replace backend validation.

### Node 4A: Calculate Cash via FastAPI

**Type:** HTTP Request

**Purpose:** Send valid input to Python.

**Configuration:**
- Method: POST
- URL: `http://host.docker.internal:8000/api/cash-loads/calculate`
- Body Content Type: JSON
- Authentication: None (local prototype)

**Request Fields:**
- atm_id
- denomination
- bill_count
- currency

The FastAPI endpoint independently validates
the request and calculates the cash total.

### Node 5A: Return Success

**Type:** Respond to Webhook

**Purpose:** Return the successful calculation.

**Configuration:**
- Respond With: First Incoming Item
- Response Code: 200

### Node 4B: Create Validation Error

**Type:** Edit Fields (Set)

**Purpose:** Build a structured error response.

**Output:**
- validation_status: invalid
- message: ATM input failed preliminary validation

### Node 5B: Return Validation Error

**Type:** Respond to Webhook

**Purpose:** Return preliminary validation errors.

**Configuration:**
- Respond With: First Incoming Item
- Response Code: 400

## 6. API Contract

### Endpoint

POST `/api/cash-loads/calculate`

### Request Content Type

`application/json`

### Request Example

```json
{
  "atm_id": "ATM-001",
  "denomination": 100,
  "bill_count": 25,
  "currency": "CAD"
}
```

### Request Fields

| Field | Type | Required | Description |
|---|---|---|---|
| atm_id | String | Yes | ATM terminal identifier |
| denomination | Integer | Yes | CAD banknote denomination |
| bill_count | Integer | Yes | Number of banknotes |
| currency | String | Yes | Currency code (CAD) |

### Backend Validation Rules

- ATM ID must begin with `ATM-`.
- ATM ID must contain a terminal identifier.
- Denomination must be 5, 10, 20, 50, or 100.
- Bill count must be an integer from 1 to 10,000.
- Currency must be CAD.

### Business Calculation

```
cash_total = denomination × bill_count
```

### Successful Response

HTTP Status: 200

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

### Preliminary Validation Error

HTTP Status: 400

```json
{
  "validation_status": "invalid",
  "message": "ATM input failed preliminary validation"
}
```

### Backend Validation Error

The FastAPI endpoint returns HTTP 422 when
its Pydantic validation rejects a request.

The current n8n workflow does not normalize
HTTP 422 into a client-friendly response.
Instead, the HTTP Request node normally fails.

### Other Errors

Network failures and unexpected backend errors
are not yet handled by a dedicated error workflow.

## 7. Testing

### Test Environment

- Operating System: Windows
- Workflow Engine: n8n (Docker)
- Backend: Python / FastAPI
- Database: PostgreSQL (not used by this workflow)

### Test Cases

| Test ID | Scenario | ATM ID | Denomination | Bill Count | Currency | Expected HTTP Status | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|---|---|---|---|
| TC01 | Valid cash load | ATM-001 | 100 | 25 | CAD | 200 | cash_total = 2500 | Pending | Not Run |
| TC02 | Negative bill count | ATM-001 | 100 | -5 | CAD | 400 | Preliminary validation failed | Pending | Not Run |
| TC03 | Another valid cash load | ATM-002 | 50 | 40 | CAD | 200 | cash_total = 2000 | Pending | Not Run |
| TC04 | Invalid denomination | ATM-003 | 123 | 10 | CAD | 422 (FastAPI) | Backend validation rejected; n8n execution fails | Pending | Not Run |
| TC05 | Empty ATM ID | "" | 100 | 25 | CAD | 400 | Preliminary validation failed | Pending | Not Run |
| TC06 | Invalid ATM ID format | INVALID-001 | 100 | 25 | CAD | 422 (FastAPI) | Backend validation rejected; n8n execution fails | Pending | Not Run |
| TC07 | Invalid currency | ATM-001 | 100 | 25 | USD | 400 | Preliminary validation failed | Pending | Not Run |
| TC08 | Zero bill count | ATM-001 | 100 | 0 | CAD | 400 | Preliminary validation failed | Pending | Not Run |

### Testing Procedure

1. Start n8n and FastAPI.
2. Open the n8n workflow.
3. Start listening for a test webhook event.
4. Send an HTTP POST request from PowerShell using the test inputs.
5. Inspect the workflow execution.
6. Record the HTTP response and output.
7. Compare actual results against expectations.
8. Update the test table.

### Test Status Definitions

- Pass: Actual behavior matches expected behavior.
- Fail: Actual behavior differs from expectations.
- Not Run: Test has not been executed.
- Blocked: Test cannot run due to an external issue.
