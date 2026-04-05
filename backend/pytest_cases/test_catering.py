import pytest
from datetime import datetime, timedelta

def test_get_functions_requires_auth(client):
    # No headers sent
    response = client.get("/api/catering/functions")
    
    # CHANGE THIS from 403 to 401:
    assert response.status_code == 401

def test_get_functions_success(client, visitor_headers):
    response = client.get("/api/catering/functions", headers=visitor_headers)
    assert response.status_code == 200
    assert "data" in response.json()
    assert type(response.json()["data"]) is list

def test_inquiry_15_day_rule(client, visitor_headers):
    # --- ADD THIS BLOCK to seed the database first ---
    client.post("/api/auth/signup", json={
        "name": "15 Day Rule Test User",
        "phone_number": "9998887777",
        "password": "testpassword123"
    })
    # ------------------------------------------------

    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    
    response = client.post("/api/catering/inquiry", headers=visitor_headers, json={
        "phone_number": "9998887777",
        "function_id": 1,
        "dates_of_function": [tomorrow]
    })
    
    assert response.status_code == 400
    assert "15 days" in response.json()["detail"]

def test_admin_dashboard_security_block(client, visitor_headers):
    """Crucial security test: Ensure Visitors cannot see Admin leads"""
    response = client.get("/api/catering/admin/leads", headers=visitor_headers)
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_admin_dashboard_success(client, admin_headers):
    """Ensure Admins CAN see the leads"""
    response = client.get("/api/catering/admin/leads", headers=admin_headers)
    assert response.status_code == 200
    assert "data" in response.json()

def test_add_catalog_item_admin_only(client, admin_headers):
    response = client.post("/api/catering/catalog", headers=admin_headers, json={
        "item_name": "Pytest Special Sweet",
        "course_category": "Dessert",
        "price": 100.0,
        "is_available": True
    })
    assert response.status_code == 200
    assert "item_id" in response.json()