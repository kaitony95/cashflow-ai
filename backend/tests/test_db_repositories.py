import os
from pathlib import Path

import pytest

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from backend.app.db.base import Base
from backend.app.db import models
from backend.app.db.repositories import (
    create_receipt,
    get_receipt,
    get_atm_receipts,
)
from backend.app.schemas import (
    DenominationItem,
    ReceiptExtraction,
)


ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


@pytest.fixture(scope="module")
def test_engine():
    url = os.environ["TEST_DATABASE_URL"]

    db_name = make_url(url).database

    if db_name != "cashflow_test":
        raise RuntimeError(
            "Tests must use the cashflow_test database"
        )

    engine = create_engine(url)

    # For this introductory DB test, initialize the
    # schema in the dedicated test database.
    Base.metadata.create_all(engine)

    yield engine

    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


def make_receipt():
    return ReceiptExtraction(
        atm_id="ATM-TEST-001",
        date="2026-12-17",
        currency="CAD",
        denominations=[
            DenominationItem(value=100, count=10),
            DenominationItem(value=50, count=20),
        ],
        reported_total=2000,
    )


def test_01_create_receipt(db_session):
    receipt = create_receipt(
        db_session,
        make_receipt(),
    )

    assert receipt.id is not None
    assert receipt.calculated_total == 2000
    assert receipt.validation_status == "valid"


def test_02_get_receipt(db_session):
    created = create_receipt(
        db_session,
        make_receipt(),
    )

    result = get_receipt(
        db_session,
        created.id,
    )

    assert result is not None
    assert result.atm.atm_id == "ATM-TEST-001"
    assert len(result.items) == 2
    assert len(result.audit_logs) == 1


def test_03_get_atm_receipts(db_session):
    create_receipt(
        db_session,
        make_receipt(),
    )

    result = get_atm_receipts(
        db_session,
        "ATM-TEST-001",
    )

    assert len(result) == 1
    assert result[0].calculated_total == 2000


def test_04_receipt_total_mismatch(db_session):
    receipt = make_receipt()
    receipt.reported_total = 2500

    created = create_receipt(
        db_session,
        receipt,
    )

    assert created.calculated_total == 2000
    assert created.reported_total == 2500
    assert created.validation_status == "review_required"


def test_05_invalid_receipt_not_saved(db_session):
    receipt = make_receipt()
    receipt.denominations = [
        DenominationItem(value=123, count=10)
    ]

    with pytest.raises(ValueError):
        create_receipt(db_session, receipt)

    stored = db_session.scalars(
        select(models.Receipt)
    ).all()

    assert stored == []
