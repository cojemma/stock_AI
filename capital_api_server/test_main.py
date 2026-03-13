from fastapi.testclient import TestClient
from main import app
from wrapper import api_wrapper

# Ensure we are in mock mode for testing
api_wrapper.mock_mode = True

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok", 
        "mock_mode": True, 
        "initialized": True  # Since mock_mode auto-initializes
    }

def test_login_success():
    # In mock mode, only "test" / "test" succeeds
    response = client.post(
        "/login",
        json={"user_id": "test", "password": "test", "authority_flag": 0}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["code"] == 0
    assert data["message"] == "Success"

def test_login_fail():
    response = client.post(
        "/login",
        json={"user_id": "wrong", "password": "password", "authority_flag": 0}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is False
    assert data["code"] == 1001

def test_order():
    response = client.post(
        "/order",
        json={
            "user_id": "test",
            "stock_no": "2330",
            "full_account": "abc",
            "price": "100.5",
            "qty": 1
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["code"] == 0

def test_quote_subscribe():
    response = client.post(
        "/quote/subscribe",
        json={
            "stock_no": "2330",
            "page_no": 1
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["stock_no"] == "2330"

def test_get_quote_success():
    # First subscribe so the mock wrapper injects dummy data
    client.post(
        "/quote/subscribe",
        json={
            "stock_no": "2330",
            "page_no": 1
        }
    )
    
    response = client.get("/quote/2330")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["stock_no"] == "2330"
    assert data["price"] == 100.5
    assert data["qty"] == 42
    
def test_get_quote_not_found():
    response = client.get("/quote/9999")
    assert response.status_code == 404
