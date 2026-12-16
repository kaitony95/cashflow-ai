from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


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
