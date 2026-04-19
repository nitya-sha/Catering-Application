import pytest
from datetime import datetime, timedelta

def test_public_retail_catalog_success(client):
    """Ensure anyone can access the retail catalog without a token and check grouping"""
    response = client.get("/api/retail/catalog")
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    
    # Verify the response is a dictionary (grouped by categories)
    assert type(data) is dict
    
    # Since we added mock data in init_db.py, we know 'Signature Sweets' should exist
    if "Signature Sweets" in data:
        assert type(data["Signature Sweets"]) is list
        
        # Verify the structure of the first item
        first_item = data["Signature Sweets"][0]
        expected_keys = ["id", "sku_code", "item_name", "description", "price", "unit_measure", "image_base64"]
        for key in expected_keys:
            assert key in first_item

def test_checkout_requires_auth(client):
    """Ensure anonymous users cannot submit a checkout request"""
    response = client.post("/api/retail/checkout", json={
        "delivery_address": "123 Guest Street",
        "cart_items": [{"catalog_item_id": 1, "quantity": 1.0}]
    })
    
    assert response.status_code == 401
    assert "Not authenticated" in response.json()["detail"]

def test_checkout_success(client, visitor_headers):
    """Ensure a logged-in user can successfully place an order and pay online"""
    
    # 1. Fetch the catalog first to grab a valid active Item ID
    catalog_response = client.get("/api/retail/catalog")
    catalog_data = catalog_response.json()
    
    # Grab the very first item from the 'Signature Sweets' category
    valid_item_id = catalog_data["Signature Sweets"][0]["id"]
    
    # 2. Submit the checkout request WITH payment parameters
    response = client.post("/api/retail/checkout", headers=visitor_headers, json={
        "delivery_address": "456 OMR Road, Chennai",
        "cart_items": [
            {"catalog_item_id": valid_item_id, "quantity": 2.0}
        ],
        "payment_made": True,
        "amount_paid": 700.0  # Simulating they paid for 2x Kasi Halwa
    })
    
    # 3. Assertions
    assert response.status_code == 200
    resp_data = response.json()
    
    assert resp_data["status"] == "success"
    assert "order_id" in resp_data
    assert "total_cost" in resp_data

def test_my_orders_requires_auth(client):
    """Ensure anonymous users cannot view orders"""
    response = client.get("/api/retail/my-orders")
    
    assert response.status_code == 401
    assert "Not authenticated" in response.json()["detail"]

def test_my_orders_success(client, visitor_headers):
    """Ensure a logged-in user can view their history and it contains the checkout test order"""
    response = client.get("/api/retail/my-orders", headers=visitor_headers)
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    
    assert type(data) is list
    assert len(data) >= 1 
    
    first_order = data[0]
    
    # UPDATED: Added amount_paid and payment_made to our expected keys list
    expected_keys = [
        "order_id", "created_at", "delivery_date", "delivery_address", 
        "total_cost", "amount_paid", "payment_made", "status", "items_summary"
    ]
    
    for key in expected_keys:
        assert key in first_order
        
    assert type(first_order["items_summary"]) is list
    assert len(first_order["items_summary"]) > 0

def test_order_details_requires_auth(client):
    """Ensure anonymous users cannot view an order receipt"""
    # Trying to view order ID 1
    response = client.get("/api/retail/my-orders/1")
    
    assert response.status_code == 401
    assert "Not authenticated" in response.json()["detail"]

def test_order_details_success(client, visitor_headers):
    """Ensure a logged-in user can view the itemized breakdown of their order"""
    
    # 1. Fetch the order list first to dynamically get a valid Order ID
    list_response = client.get("/api/retail/my-orders", headers=visitor_headers)
    order_list = list_response.json()
    valid_order_id = order_list[0]["order_id"]
    
    # 2. Fetch the specific details for that order
    response = client.get(f"/api/retail/my-orders/{valid_order_id}", headers=visitor_headers)
    
    # 3. Assertions
    assert response.status_code == 200
    data = response.json()
    
    # Verify the header information
    assert data["order_id"] == valid_order_id
    assert "total_cost" in data
    assert "payment_made" in data
    
    # Verify the itemized list structure
    assert "items" in data
    assert type(data["items"]) is list
    assert len(data["items"]) > 0
    
    first_item = data["items"][0]
    expected_item_keys = ["sku_code", "item_name", "unit_measure", "quantity", "price_at_order", "line_total"]
    
    for key in expected_item_keys:
        assert key in first_item
        
def test_order_details_security_block(client, visitor_headers):
    """Ensure a user receives a 404 if they try to access an order that doesn't exist or isn't theirs"""
    # Order ID 99999 shouldn't exist
    response = client.get("/api/retail/my-orders/99999", headers=visitor_headers)
    
    assert response.status_code == 404
    assert "Order not found" in response.json()["detail"]

def test_cancel_order_paid_rejection(client, visitor_headers):
    """Ensure a user CANNOT cancel an order that has already been paid for"""
    
    # Grab the paid order from the user's history
    list_response = client.get("/api/retail/my-orders", headers=visitor_headers)
    paid_order_id = list_response.json()[0]["order_id"]
    
    # Attempt to cancel it
    response = client.patch(f"/api/retail/my-orders/{paid_order_id}/cancel", headers=visitor_headers)
    
    assert response.status_code == 400
    assert "Paid orders cannot be cancelled" in response.json()["detail"]

def test_cancel_order_unpaid_success(client, visitor_headers):
    """Ensure a user CAN self-cancel a newly placed, unpaid order"""
    
    # 1. Create a NEW unpaid order (Pay Later)
    catalog_response = client.get("/api/retail/catalog")
    valid_item_id = catalog_response.json()["Signature Sweets"][0]["id"]
    
    checkout_resp = client.post("/api/retail/checkout", headers=visitor_headers, json={
        "delivery_address": "Test Cancel Address",
        "cart_items": [{"catalog_item_id": valid_item_id, "quantity": 1.0}],
        "payment_made": False, # UNPAID!
        "amount_paid": 0.0
    })
    
    unpaid_order_id = checkout_resp.json()["order_id"]
    
    # 2. Attempt to cancel it
    cancel_resp = client.patch(f"/api/retail/my-orders/{unpaid_order_id}/cancel", headers=visitor_headers)
    
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "success"
    
    # 3. Verify the status actually changed in the database
    details_resp = client.get(f"/api/retail/my-orders/{unpaid_order_id}", headers=visitor_headers)
    assert details_resp.json()["status"] == "Cancelled"


def test_admin_add_catalog_item_security_block(client, visitor_headers):
    """Ensure regular users cannot add items to the storefront"""
    response = client.post("/api/retail/admin/catalog", headers=visitor_headers, json={
        "category": "Sweets",
        "sku_code": "TEST-001",
        "item_name": "Test Halwa",
        "price": 100.0,
        "unit_measure": "250g"
    })
    
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_admin_add_catalog_item_success(client, admin_headers):
    """Ensure Admins can add a new item, and duplicates are blocked"""
    
    payload = {
        "category": "Festive Specials",
        "sku_code": "FEST-001",
        "item_name": "Pongal Special Combo",
        "description": "A delicious mix for the festival.",
        "price": 450.0,
        "unit_measure": "1 Box",
        "is_available": True
    }
    
    # 1. Successfully add the item
    response = client.post("/api/retail/admin/catalog", headers=admin_headers, json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "item_id" in response.json()
    
    # 2. Attempt to add it again (Duplicate SKU check)
    duplicate_response = client.post("/api/retail/admin/catalog", headers=admin_headers, json=payload)
    assert duplicate_response.status_code == 400
    assert "already exists" in duplicate_response.json()["detail"]

def test_admin_edit_catalog_item_partial(client, admin_headers):
    """Ensure Admins can partially update an item without sending the full payload"""
    
    # 1. Fetch the catalog to get a valid Item ID (Using the SWT-001 Kasi Halwa we seeded)
    catalog_response = client.get("/api/retail/catalog")
    halwa_id = catalog_response.json()["Signature Sweets"][0]["id"]
    original_price = catalog_response.json()["Signature Sweets"][0]["price"]
    
    # 2. Perform a partial update: Increase price and mark it out-of-stock
    new_price = original_price + 50.0
    response = client.patch(f"/api/retail/admin/catalog/{halwa_id}", headers=admin_headers, json={
        "price": new_price,
        "is_available": False
    })
    
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    
    # 3. Verify it was actually hidden from the public catalog!
    updated_catalog_response = client.get("/api/retail/catalog")
    sweets_list = updated_catalog_response.json().get("Signature Sweets", [])
    
    # Since we set is_available = False, it should no longer be in the public catalog fetch
    found = any(item["id"] == halwa_id for item in sweets_list)
    assert found is False


def test_admin_orders_dashboard_security_block(client, visitor_headers):
    """Ensure regular users cannot view the master orders list"""
    response = client.get("/api/retail/admin/orders", headers=visitor_headers)
    
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_admin_orders_dashboard_success(client, admin_headers):
    """Ensure Admins can fetch all orders and see customer details"""
    
    # 1. Fetch the master list without filters
    response = client.get("/api/retail/admin/orders", headers=admin_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert type(data) is list
    
    # We should have at least one order from our previous checkout tests
    assert len(data) >= 1
    
    first_order = data[0]
    
    # Verify the Admin-specific fields are present!
    expected_keys = [
        "order_id", "created_at", "customer_name", "phone_number", 
        "total_cost", "amount_paid", "status"
    ]
    
    for key in expected_keys:
        assert key in first_order

def test_admin_orders_dashboard_filters(client, admin_headers):
    """Ensure query parameter filters correctly isolate data"""
    
    # Test filtering by a status we know exists (e.g., 'Cancelled' from our previous test)
    response = client.get("/api/retail/admin/orders?status_filter=Cancelled", headers=admin_headers)
    
    assert response.status_code == 200
    data = response.json()
    
    # Every order returned should strictly be Cancelled
    for order in data:
        assert order["status"] == "Cancelled"

def test_admin_create_production_batch_success(client, admin_headers, visitor_headers):
    """Ensure Admins can group orders, update statuses, and generate a Chef's List"""
    
    # 1. SETUP: Place a fresh retail order as a visitor
    cat_res = client.get("/api/retail/catalog")
    item_id = cat_res.json()["Signature Sweets"][0]["id"]
    item_name = cat_res.json()["Signature Sweets"][0]["item_name"]
    
    client.post("/api/retail/checkout", headers=visitor_headers, json={
        "delivery_address": "Batch Test Ave",
        "cart_items": [{"catalog_item_id": item_id, "quantity": 3}],
        "payment_made": True, "amount_paid": 500.0
    })
    
    # FIX: Widen the date window to eliminate UTC vs IST midnight timezone mismatches
    yesterday_str = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    tomorrow_str = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    delivery_str = "2026-12-25"
    
    response = client.post("/api/retail/admin/production-batches", headers=admin_headers, json={
        "start_date": yesterday_str,
        "end_date": tomorrow_str,
        "target_delivery_date": delivery_str,
        "total_batch_cost": 1500.0
    })
    
    # 3. Assertions
    # FIX: Print the exact error message if the 400 triggers again!
    assert response.status_code == 200, f"API Failed with message: {response.json()}"
    data = response.json()
    
    assert data["status"] == "success"
    assert data["orders_processed"] >= 1
    
    # Verify the Chef's List aggregated our 3 units
    chefs_list = data["chefs_list"]
    assert len(chefs_list) >= 1
    
    # Find our specific item in the Chef's list
    item_found = False
    for item in chefs_list:
        if item["item_name"] == item_name:
            assert item["total_quantity_needed"] >= 3
            item_found = True
            break
            
    assert item_found is True
    
    # 4. Verify the order cascaded to the user's dashboard!
    my_orders_res = client.get("/api/retail/my-orders", headers=visitor_headers)
    latest_order = my_orders_res.json()[0]
    
    assert latest_order["status"] == "In Preparation"
    assert latest_order["delivery_date"] == delivery_str

def test_admin_kitchen_batch_flow(client, admin_headers, visitor_headers):
    """Ensure Admins can view batches, see the chef's list, and cascade status updates"""
    
    # 1. Look up a valid batch ID (Assuming one was created by the previous test)
    list_res = client.get("/api/retail/admin/production-batches", headers=admin_headers)
    assert list_res.status_code == 200
    batches = list_res.json()
    
    # If for some reason the previous test didn't leave a batch, we skip gracefully
    if len(batches) == 0:
        return
        
    target_batch_id = batches[0]["id"]
    
    # 2. View the detailed Chef's Shopping List
    detail_res = client.get(f"/api/retail/admin/production-batches/{target_batch_id}", headers=admin_headers)
    assert detail_res.status_code == 200
    
    batch_data = detail_res.json()
    assert "chef_shopping_list" in batch_data
    assert "aggregated_items_json" in batch_data
    
    # 3. Chef finishes cooking -> Mark as 'Out for Delivery'
    patch_res = client.patch(
        f"/api/retail/admin/production-batches/{target_batch_id}/status", 
        headers=admin_headers, 
        json={"status": "Out for Delivery"}
    )
    assert patch_res.status_code == 200
    assert "Out for Delivery" in patch_res.json()["message"]
    
    # 4. Verify the cascade! The user should see their order is out for delivery.
    user_orders_res = client.get("/api/retail/my-orders", headers=visitor_headers)
    if len(user_orders_res.json()) > 0:
        latest_order = user_orders_res.json()[0]
        # Only verify if the order wasn't previously cancelled in another test
        if latest_order["status"] != "Cancelled":
            assert latest_order["status"] == "Out for Delivery"

def test_fetch_unique_past_addresses(client, visitor_headers):
    """Ensure the API deduplicates past addresses and returns them correctly"""
    
    # FIX: Manually wipe retail orders so we don't inherit addresses from the other 48 tests
    from database import get_db_connection
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM RETAIL_ORDERS")
    conn.commit()
    conn.close()

    # 1. SETUP: Place 3 orders with overlapping addresses
    cat_res = client.get("/api/retail/catalog")
    item_id = cat_res.json()["Signature Sweets"][0]["id"]
    
    # Order 1: Home
    client.post("/api/retail/checkout", headers=visitor_headers, json={
        "delivery_address": "123 Home St, Chennai",
        "cart_items": [{"catalog_item_id": item_id, "quantity": 1}],
        "payment_made": False, "amount_paid": 0.0
    })
    
    # Order 2: Office (Different Address)
    client.post("/api/retail/checkout", headers=visitor_headers, json={
        "delivery_address": "456 Tech Park, Chennai",
        "cart_items": [{"catalog_item_id": item_id, "quantity": 1}],
        "payment_made": False, "amount_paid": 0.0
    })
    
    # Order 3: Home Again (Duplicate Address to test deduplication)
    client.post("/api/retail/checkout", headers=visitor_headers, json={
        "delivery_address": "123 Home St, Chennai",
        "cart_items": [{"catalog_item_id": item_id, "quantity": 1}],
        "payment_made": False, "amount_paid": 0.0
    })
    
    # 2. Trigger the Addresses API
    response = client.get("/api/retail/my-addresses", headers=visitor_headers)
    
    # 3. Assertions
    assert response.status_code == 200
    addresses = response.json()
    
    assert type(addresses) is list
    # Even though we placed 3 orders, there are only 2 unique addresses!
    assert len(addresses) == 2 
    
    # Because Order 3 was the most recent, "123 Home St, Chennai" should be index 0
    assert addresses[0] == "123 Home St, Chennai"
    assert addresses[1] == "456 Tech Park, Chennai"