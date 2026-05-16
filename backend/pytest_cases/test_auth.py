import pytest
import random

# Use a unique phone number for tests
TEST_PHONE = f"555{random.randint(1000000, 9999999)}"

# Module-level token storage — populated after login test runs
_real_token = None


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
    response = client.post("/api/auth/signup", json={
        "name": "Duplicate User",
        "phone_number": TEST_PHONE,
        "password": "testpassword123"
    })
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()

def test_login_success(client):
    global _real_token
    response = client.post("/api/auth/login", json={
        "phone_number": TEST_PHONE,
        "password": "testpassword123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    _real_token = response.json()["access_token"]

def test_login_wrong_password(client):
    response = client.post("/api/auth/login", json={
        "phone_number": TEST_PHONE,
        "password": "wrongpassword"
    })
    assert response.status_code == 401

# ── Update Profile (US: account management) ────────────────────────────────

def test_update_profile_requires_auth(client):
    """Unauthenticated request to update profile must be rejected"""
    response = client.put("/api/auth/update-profile", json={"new_name": "Hacker"})
    assert response.status_code == 401

def test_update_profile_success(client):
    """Authenticated user can update their display name"""
    assert _real_token is not None, "test_login_success must run first"
    headers = {"Authorization": f"Bearer {_real_token}"}
    response = client.put("/api/auth/update-profile", headers=headers, json={
        "new_name": "Pytest Updated User"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"

# ── Change Password ─────────────────────────────────────────────────────────

def test_change_password_requires_auth(client):
    """Unauthenticated request to change password must be rejected"""
    response = client.put("/api/auth/change-password", json={
        "current_password": "testpassword123",
        "new_password": "newpassword456"
    })
    assert response.status_code == 401

def test_change_password_wrong_current(client):
    """Backend must reject a password change if the current password is incorrect"""
    assert _real_token is not None, "test_login_success must run first"
    headers = {"Authorization": f"Bearer {_real_token}"}
    response = client.put("/api/auth/change-password", headers=headers, json={
        "current_password": "notmypassword",
        "new_password": "newpassword456"
    })
    assert response.status_code in [400, 401]

def test_change_password_success(client):
    """Authenticated user can successfully change their password"""
    assert _real_token is not None, "test_login_success must run first"
    headers = {"Authorization": f"Bearer {_real_token}"}
    response = client.put("/api/auth/change-password", headers=headers, json={
        "current_password": "testpassword123",
        "new_password": "newpassword456"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Old password must no longer work
    old_login = client.post("/api/auth/login", json={
        "phone_number": TEST_PHONE, "password": "testpassword123"
    })
    assert old_login.status_code == 401

    # New password must work
    new_login = client.post("/api/auth/login", json={
        "phone_number": TEST_PHONE, "password": "newpassword456"
    })
    assert new_login.status_code == 200

# ── Admin Customer Lookup (US13: Walk-in Order Confirmation) ────────────────

def test_admin_customer_lookup_security_block(client, visitor_headers):
    """Regular users must not be able to look up other customers (US13 admin gate)"""
    response = client.get(
        f"/api/auth/admin/customer-lookup?phone={TEST_PHONE}",
        headers=visitor_headers
    )
    assert response.status_code == 403

def test_admin_customer_lookup_success(client, admin_headers):
    """Admin can look up a registered customer by phone number (US13)"""
    response = client.get(
        f"/api/auth/admin/customer-lookup?phone={TEST_PHONE}",
        headers=admin_headers
    )
    assert response.status_code == 200
    data = response.json()
    # Should return at least name or user_id for pre-filling walk-in forms
    assert "name" in data or "user_id" in data

def test_admin_customer_lookup_not_found(client, admin_headers):
    """Admin receives a clean 404 for an unregistered phone number"""
    response = client.get(
        "/api/auth/admin/customer-lookup?phone=0000000001",
        headers=admin_headers
    )
    assert response.status_code == 404
