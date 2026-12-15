from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

# TC01 - Valid cash load
def test_01_valid_cash_load():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "ATM-001",
            "denomination": 100,
            "bill_count": 25,
            "currency": "CAD",
        },
    )

    assert response.status_code == 200
    assert response.json()["cash_total"] == 2500

# TC02 - Negative bill count
def test_02_negative_bill_count():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "ATM-001",
            "denomination": 100,
            "bill_count": -5,
            "currency": "CAD",
        },
    )

    assert response.status_code == 422

# TC03 - Valid cash load with different denomination
def test_03_valid_cash_load():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "ATM-002",
            "denomination": 50,
            "bill_count": 40,
            "currency": "CAD",
        },
    )

    assert response.status_code == 200
    assert response.json()["cash_total"] == 2000

# TC04 - Invalid denomination
def test_04_invalid_denomination():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "ATM-003",
            "denomination": 123,
            "bill_count": 10,
            "currency": "CAD",
        },
    )

    assert response.status_code == 422

# TC05 - Empty ATM ID
def test_05_empty_atm_id():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "",
            "denomination": 100,
            "bill_count": 25,
            "currency": "CAD",
        },
    )

    assert response.status_code == 422

# TC06 - Invalid ATM ID
def test_06_invalid_atm_id():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "INVALID-001",
            "denomination": 100,
            "bill_count": 25,
            "currency": "CAD",
        },
    )

    assert response.status_code == 422

# TC07 - Invalid currency
def test_07_invalid_currency():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "ATM-001",
            "denomination": 100,
            "bill_count": 25,
            "currency": "USD",
        },
    )

    assert response.status_code == 422

# TC08 - Zero bill count
def test_08_zero_bill_count():
    response = client.post(
        "/api/cash-loads/calculate",
        json={
            "atm_id": "ATM-001",
            "denomination": 100,
            "bill_count": 0,
            "currency": "CAD",
        },
    )

    assert response.status_code == 422
