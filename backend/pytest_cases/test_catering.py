import pytest
from datetime import datetime, timedelta, timezone

# Define IST Timezone for test consistency
IST = timezone(timedelta(hours=5, minutes=30))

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

    # UPDATED: Use explicit IST to calculate "tomorrow" so it perfectly matches backend validation
    tomorrow = (datetime.now(IST) + timedelta(days=1)).strftime("%Y-%m-%d")
    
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

#new
def test_analytics_security_block(client, visitor_headers):
    """Ensure regular users/visitors cannot access the financial analytics"""
    response = client.get("/api/catering/analytics", headers=visitor_headers)
    
    # Assertions
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

#new
def test_analytics_success(client, admin_headers):
    """Ensure Admins can successfully fetch the analytics dashboard data"""
    response = client.get("/api/catering/analytics", headers=admin_headers)
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    
    # Verify the exact JSON structure the frontend expects
    assert "monthly_revenue" in data
    assert "monthly_enquiries" in data
    assert type(data["monthly_revenue"]) is list
    assert type(data["monthly_enquiries"]) is list

def test_fetch_catalog_requires_auth(client):
    """Ensure completely unauthenticated users cannot access the catalog"""
    response = client.get("/api/catering/catalog")
    
    # Assertions
    assert response.status_code == 401 # Missing token
    assert "Not authenticated" in response.json()["detail"]

def test_fetch_catalog_visitor_access(client, visitor_headers):
    """Ensure regular users (Visitors) CAN successfully fetch the catalog for menu editing"""
    response = client.get("/api/catering/catalog", headers=visitor_headers)
    
    # Assertions
    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_fetch_catalog_admin_access(client, admin_headers):
    """Ensure Admins can successfully fetch the catalog and verify structure"""
    response = client.get("/api/catering/catalog", headers=admin_headers)
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert "data" in data
    assert type(data["data"]) is list
    
    # Verify the keys match the exact frontend requirement
    if len(data["data"]) > 0:
        first_item = data["data"][0]
        expected_keys = ["id", "item_name", "course_category", "sub_category", "price", "is_available"]
        for key in expected_keys:
            assert key in first_item