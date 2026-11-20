# CashFlow AI

An AI-assisted financial document processing and
automation system.

## Business Problem

Manual recording of ATM cash replenishment receipts
is time-consuming and prone to data entry mistakes.

## Planned Solution

- Scan and extract receipt data
- Validate cash denominations and totals
- Store financial records in PostgreSQL
- Automate workflows using n8n
- Flag exceptions for human review
- Generate historical reports

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- n8n
- Docker
- OCR / Vision AI (to be added)

## Status

Day 1: Development environment setup.

## Local Development

### Prerequisites

- Python 3.12+
- Docker Desktop
- Docker Compose
- Git

### Installation

1. Create and activate a Python virtual environment.
2. Install `backend/requirements.txt`.
3. Copy `.env.example` to `.env`.
4. Set a strong local PostgreSQL password.
5. Run `docker compose up -d`.
6. Start FastAPI using Uvicorn.
7. Open n8n at `http://localhost:5678`.

### API

- Root: http://localhost:8000
- Health: http://localhost:8000/health
- Swagger: http://localhost:8000/docs

### Tests

Run:

`python -m pytest backend/tests -v`

### Notes

This is a local development environment.
It is not configured for public production deployment.