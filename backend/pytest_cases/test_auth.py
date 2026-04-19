import pytest
import random

# Use a unique phone number for tests
TEST_PHONE = f"555{random.randint(1000000, 9999999)}"

def test_signup_success(client):
    response = client.post("/api/auth/signup", json={
        "name": "Pytest User",
        "phone_number": TEST_PHONE,
        "password": "testpassword123"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "access_token" in response.json()

def test_signup_duplicate(client):
    # Running it a second time should trigger our 400 Bad Request interceptor
    response = client.post("/api/auth/signup", json={
        "name": "Duplicate User",
        "phone_number": TEST_PHONE,
        "password": "testpassword123"
    })
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()

def test_login_success(client):
    response = client.post("/api/auth/login", json={
        "phone_number": TEST_PHONE,
        "password": "testpassword123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_wrong_password(client):
    response = client.post("/api/auth/login", json={
        "phone_number": TEST_PHONE,
        "password": "wrongpassword"
    })
    assert response.status_code == 401 # Unauthorized

    