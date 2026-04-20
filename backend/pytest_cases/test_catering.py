import pytest
from datetime import datetime, timedelta, timezone
from database import get_db_connection
import json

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

def test_fetch_procurement_security_block(client, visitor_headers):
    """Ensure regular users/visitors cannot view the admin shopping lists"""
    response = client.get("/api/catering/orders/1/procurement", headers=visitor_headers)
    
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_fetch_procurement_not_found(client, admin_headers):
    """Ensure an Admin receives a clean 404 if the procurement list hasn't been generated yet"""
    # Assuming order ID 99999 doesn't exist or hasn't had a list generated
    response = client.get("/api/catering/orders/99999/procurement", headers=admin_headers)
    
    assert response.status_code == 404
    assert "Procurement details not found" in response.json()["detail"]


def test_save_procurement_security_block(client, visitor_headers):
    """Ensure regular users cannot overwrite Admin shopping lists"""
    response = client.post("/api/catering/orders/1/procurement", headers=visitor_headers, json={
        "shopping_list_text": "50kg Rice",
        "total_material_cost": 5000,
        "delivery_status": "Pending"
    })
    
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_save_procurement_invalid_status(client, admin_headers):
    """Ensure the backend rejects invalid delivery status strings"""
    response = client.post("/api/catering/orders/1/procurement", headers=admin_headers, json={
        "shopping_list_text": "50kg Rice",
        "total_material_cost": 5000,
        "delivery_status": "Arriving Tomorrow" # Invalid value!
    })
    
    assert response.status_code == 400
    assert "Must be 'Pending' or 'Delivered'" in response.json()["detail"]

def test_save_procurement_not_found_order(client, admin_headers):
    """Ensure it returns a 404 if the Admin tries to attach a list to a non-existent order"""
    response = client.post("/api/catering/orders/99999/procurement", headers=admin_headers, json={
        "shopping_list_text": "50kg Rice",
        "total_material_cost": 5000,
        "delivery_status": "Pending"
    })
    
    assert response.status_code == 404
    assert "does not exist" in response.json()["detail"]

def test_update_procurement_partial_success(client, admin_headers):
    """Ensure the backend accepts a partial payload (e.g., just updating the status)"""
    
    # --- FIX: Inject a dummy Catering Order into the DB so we don't get a 404 ---
    conn = get_db_connection()
    cur = conn.cursor()
    # Create a fake lead and order just for this test
    cur.execute("INSERT OR IGNORE INTO SALES_LEADS (id, user_id, function_id, status) VALUES (99, 1, 1, 'Confirmed')")
    cur.execute("INSERT OR IGNORE INTO CATERING_ORDERS (id, lead_id, total_bill_amount) VALUES (1, 99, 5000)")
    conn.commit()
    conn.close()
    # ----------------------------------------------------------------------------
    
    # 1. First, CREATE the procurement record so we have something to update
    client.post("/api/catering/orders/1/procurement", headers=admin_headers, json={
        "shopping_list_text": "50kg Rice",
        "total_material_cost": 5000,
        "delivery_status": "Pending"
    })
    
    # 2. Perform a PARTIAL UPDATE (Only sending the delivery_status)
    response = client.put("/api/catering/orders/1/procurement", headers=admin_headers, json={
        "delivery_status": "Delivered"
    })
    
    # Assertions
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    
    # 3. Verify it actually updated by fetching it
    verify_resp = client.get("/api/catering/orders/1/procurement", headers=admin_headers)
    assert verify_resp.json()["delivery_status"] == "Delivered"
    # Ensure the original text was NOT overwritten with Null
    assert verify_resp.json()["shopping_list_text"] == "50kg Rice"

def test_update_procurement_not_found(client, admin_headers):
    """Ensure it returns a 404 if trying to update a record that doesn't exist yet"""
    response = client.put("/api/catering/orders/99999/procurement", headers=admin_headers, json={
        "delivery_status": "Delivered"
    })
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_catering_delayed_payment_success(client, visitor_headers):
    """Ensure a user can successfully pay for an unconfirmed lead to confirm it"""
    
    # 1. Setup: Inject a dummy lead in a pending state
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Dynamically grab the test user's ID
    cur.execute("SELECT id FROM USERS WHERE phone_number = '9998887777'")
    user_row = cur.fetchone()
    visitor_id = user_row[0] if type(user_row) is tuple else user_row["id"] 
    
    # Inject the lead
    cur.execute("""
        INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status) 
        VALUES (88, ?, 1, 'Estimation Accepted')
    """, (visitor_id,))
    
    # FIX: Inject the corresponding Catering Order so the backend can find the order_id
    cur.execute("""
        INSERT OR REPLACE INTO CATERING_ORDERS (id, lead_id, total_bill_amount) 
        VALUES (88, 88, 50000)
    """)
    
    conn.commit()
    conn.close()
    
    # 2. Trigger the payment API
    response = client.post("/api/catering/leads/88/pay", headers=visitor_headers, json={
        "amount_paid": 15000.0,
        "payment_type": "Online Gateway"
    })
    
    # Assertions
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "Confirmed" in response.json()["message"]
    
    # 3. Verify it rejects a double-payment immediately after
    double_pay_response = client.post("/api/catering/leads/88/pay", headers=visitor_headers, json={
        "amount_paid": 15000.0
    })
    
    assert double_pay_response.status_code == 400
    assert "currently 'Confirmed'" in double_pay_response.json()["detail"]

def test_catering_delayed_payment_security(client, visitor_headers):
    """Ensure a user cannot pay for/access a lead that doesn't belong to them"""
    
    # Attempt to pay for Lead ID 99 (which belongs to User 1 from a previous test)
    response = client.post("/api/catering/leads/99/pay", headers=visitor_headers, json={
        "amount_paid": 500.0
    })
    
    assert response.status_code == 404
    assert "not found or you do not have permission" in response.json()["detail"]


def test_admin_log_payment_security_block(client, visitor_headers):
    """Ensure regular users cannot use the admin manual payment endpoint"""
    response = client.post("/api/catering/admin/leads/1/payment", headers=visitor_headers, json={
        "amount_paid": 5000.0,
        "payment_type": "Cash"
    })
    
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_admin_log_payment_success(client, admin_headers):
    """Ensure Admin can log multiple payments (installments) successfully against the order_id"""
    
    conn = get_db_connection()
    cur = conn.cursor()
    # FIX: Use REPLACE and distinct IDs to prevent test collisions
    cur.execute("INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status) VALUES (202, 1, 1, 'Estimation Accepted')")
    cur.execute("INSERT OR REPLACE INTO CATERING_ORDERS (id, lead_id, total_bill_amount) VALUES (202, 202, 50000)")
    conn.commit()
    conn.close()
    
    # 1. Log the first payment (Advance)
    res_1 = client.post("/api/catering/admin/leads/202/payment", headers=admin_headers, json={
        "amount_paid": 10000.0,
        "payment_type": "Bank Transfer"
    })
    
    assert res_1.status_code == 200
    assert res_1.json()["total_paid"] >= 10000.0
    
    # 2. Log a second payment (Balance on day of event)
    res_2 = client.post("/api/catering/admin/leads/202/payment", headers=admin_headers, json={
        "amount_paid": 5000.0,
        "payment_type": "Cash"
    })
    
    assert res_2.status_code == 200

def test_update_my_menu_15_day_freeze_block(client, visitor_headers):
    """Ensure a regular user is blocked from editing a menu if the event is within 15 days"""
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Look up the Visitor's ID
    cur.execute("SELECT id FROM USERS WHERE phone_number = '9998887777'")
    visitor_id = cur.fetchone()["id"]
    
    # 2. Inject a lead with the correct JSON structure for an event 10 days from now
    event_date_10_days = (datetime.now() + timedelta(days=10)).strftime("%Y-%m-%d")
    event_details_json = json.dumps([{"event_name": "Day 1", "event_date": event_date_10_days}])
    
    cur.execute("""
        INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, event_details, status) 
        VALUES (77, ?, 1, ?, 'Estimation Accepted')
    """, (visitor_id, event_details_json))
    
    cur.execute("""
        INSERT OR REPLACE INTO CATERING_ORDERS (id, lead_id, total_bill_amount) 
        VALUES (77, 77, 5000)
    """)
    conn.commit()
    conn.close()

    # 3. Attempt to update the menu via the NEW customer API route
    response = client.put("/api/catering/my-leads/77/menu", headers=visitor_headers, json={
        "total_bill_amount": 5500.0,
        "menu_data": {"Signature Sweets": [{"item_name": "Kasi Halwa", "quantity": "10kg"}]}
    })

    # Assertions
    assert response.status_code == 400
    assert "locked within 15 days" in response.json()["detail"]

def test_admin_walk_in_security_block(client, visitor_headers):
    """Ensure regular users cannot use the admin walk-in endpoint"""
    response = client.post("/api/catering/admin/inquiry", headers=visitor_headers, json={
        "name": "Unauthorized User",
        "phone_number": "0000000000",
        "function_id": 1,
        "dates_of_function": ["2026-12-01"]
    })
    
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_admin_walk_in_success_and_auto_register(client, admin_headers):
    """Ensure Admin can register a new user and bypass the 15-day limit"""
    
    # 1. Create a date for TOMORROW to prove the 15-day block is bypassed
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    
    response = client.post("/api/catering/admin/inquiry", headers=admin_headers, json={
        "name": "Walkin Customer",
        "phone_number": "8888888888",
        "function_id": 1,
        "dates_of_function": [tomorrow]
    })
    
    # Assertions
    assert response.status_code == 200
    resp_data = response.json()
    
    assert resp_data["status"] == "success"
    assert "lead_id" in resp_data
    assert "menu" in resp_data
    assert "user_id" in resp_data
    
    # 2. Verify the new user was actually created in the DB
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT name, role FROM USERS WHERE phone_number = '8888888888'")
    new_user = cur.fetchone()
    conn.close()
    
    assert new_user is not None
    assert new_user["name"] == "Walkin Customer"
    assert new_user["role"] == "Visitor"


def test_admin_submit_estimation_success(client, admin_headers):
    """Ensure Admin can submit an estimation, create an order, and log a cash payment"""
    
    # 1. Setup: Inject a dummy lead in 'New Lead' status
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT OR IGNORE INTO SALES_LEADS (id, user_id, function_id, status) 
        VALUES (101, 1, 1, 'New Lead')
    """)
    conn.commit()
    conn.close()
    
    # 2. Admin submits the estimation with a Cash deposit
    response = client.post("/api/catering/admin/submit-estimation", headers=admin_headers, json={
        "lead_id": 101,
        "total_bill_amount": 100000.0,
        "menu_data": {"Signature Sweets": [{"item_name": "Kasi Halwa", "quantity": "10kg"}]},
        "payment_made": True,
        "amount_paid": 50000.0,
        "payment_type": "Cash"
    })
    
    # Assertions
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert "order_id" in response.json()
    
    order_id = response.json()["order_id"]
    
    # 3. Verify it accurately recorded the Cash payment in the DB
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT payment_type, amount_paid FROM PAYMENTS WHERE reference_order_id = ?", (order_id,))
    payment = cur.fetchone()
    
    # Verify the Lead Status was updated
    cur.execute("SELECT status FROM SALES_LEADS WHERE id = 101")
    lead_status = cur.fetchone()["status"]
    conn.close()
    
    assert payment is not None
    assert payment["payment_type"] == "Cash"
    assert payment["amount_paid"] == 50000.0
    assert lead_status == "Confirmed"


def test_update_inquiry_success(client, visitor_headers):
    """Ensure a user can successfully update their own lead's dates"""
    
    # FIX: Clean up to prevent state leakage
    from database import get_db_connection
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM SALES_LEADS")
    conn.commit()
    conn.close()

    # 1. SETUP: Create an initial lead (30 days out)
    initial_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    post_res = client.post("/api/catering/inquiry", headers=visitor_headers, json={
        "phone_number": "9998887777",
        "function_id": 1,
        "dates_of_function": [initial_date]
    })
    
    assert post_res.status_code == 200
    lead_id = post_res.json()["lead_id"]
    
    # 2. ACTION: Update the lead to a new date (40 days out) and new function
    new_date = (datetime.now() + timedelta(days=40)).strftime("%Y-%m-%d")
    put_res = client.put(f"/api/catering/leads/{lead_id}", headers=visitor_headers, json={
        "phone_number": "9998887777",
        "function_id": 2, # Changed function
        "dates_of_function": [new_date]
    })
    
    # 3. ASSERTIONS
    assert put_res.status_code == 200
    data = put_res.json()
    assert data["status"] == "success"
    assert data["lead_id"] == lead_id # ID must remain the exact same!
    assert "updated successfully" in data["message"]


def test_update_inquiry_ownership_rejection(client, visitor_headers):
    """Ensure a user cannot update a lead they do not own"""
    
    # 1. SETUP: Inject a lead owned by a DIFFERENT user (user_id = 999)
    from database import get_db_connection
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO SALES_LEADS (id, user_id, function_id, status, event_details) 
        VALUES (9999, 999, 1, 'New Lead', '[]')
    """)
    conn.commit()
    conn.close()
    
    # 2. ACTION: Our standard test visitor tries to update it
    future_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    put_res = client.put("/api/catering/leads/9999", headers=visitor_headers, json={
        "phone_number": "9998887777",
        "function_id": 1,
        "dates_of_function": [future_date]
    })
    
    # 3. ASSERTION: Must be rejected with a 404 Not Found (or 400 depending on exact message mapping)
    assert put_res.status_code in [404, 400]
    assert "not found or does not belong" in put_res.json()["detail"].lower()


def test_update_inquiry_availability_conflict(client, visitor_headers):
    """Ensure a user cannot update their lead to a date that is already Confirmed by someone else"""
    
    from database import get_db_connection
    target_date = (datetime.now() + timedelta(days=50)).strftime("%Y-%m-%d")
    
    # 1. SETUP: Inject a CONFIRMED lead for a completely different user (user_id = 999)
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Create the JSON event details exactly as the system expects
    conf_event_json = f'[{{"event_name": "Day 1", "event_date": "{target_date}"}}]'
    
    cur.execute("""
        INSERT INTO SALES_LEADS (id, user_id, function_id, status, event_details) 
        VALUES (8888, 999, 1, 'Confirmed', ?)
    """, (conf_event_json,))
    conn.commit()
    
    # 2. SETUP: Create a pending 'New Lead' for our current test user (say, 60 days out)
    safe_date = (datetime.now() + timedelta(days=60)).strftime("%Y-%m-%d")
    post_res = client.post("/api/catering/inquiry", headers=visitor_headers, json={
        "phone_number": "9998887777",
        "function_id": 1,
        "dates_of_function": [safe_date]
    })
    lead_id = post_res.json()["lead_id"]
    
    # 3. ACTION: The test user tries to update their lead to the blocked target_date
    put_res = client.put(f"/api/catering/leads/{lead_id}", headers=visitor_headers, json={
        "phone_number": "9998887777",
        "function_id": 1,
        "dates_of_function": [target_date]
    })
    
    # Clean up the injected data
    cur.execute("DELETE FROM SALES_LEADS WHERE id = 8888")
    conn.commit()
    conn.close()
    
    # 4. ASSERTION: Must be rejected with a 409 Conflict due to unavailability!
    assert put_res.status_code == 409
    assert "already fully booked" in put_res.json()["detail"].lower()


# ── Catalog Item Management (US5: Menu Change Version Control) ──────────────

def test_add_catalog_item_visitor_block(client, visitor_headers):
    """Visitors must not be able to add catalog items"""
    response = client.post("/api/catering/catalog", headers=visitor_headers, json={
        "item_name": "Visitor Hack",
        "course_category": "Dessert",
        "price": 10.0
    })
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_update_catalog_item_visitor_block(client, visitor_headers):
    """Visitors must not be able to patch catalog items"""
    response = client.patch("/api/catering/catalog/1", headers=visitor_headers, json={
        "price": 999.0
    })
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_update_catalog_item_success(client, admin_headers):
    """Admin can partially update a catalog item and changes are reflected in the catalog"""
    # 1. Fetch catalog to get a valid item id
    catalog_res = client.get("/api/catering/catalog", headers=admin_headers)
    items = catalog_res.json()["data"]
    assert len(items) > 0
    item_id = items[0]["id"]
    original_price = items[0]["price"]

    # 2. Update only the price
    new_price = original_price + 25.0
    patch_res = client.patch(f"/api/catering/catalog/{item_id}", headers=admin_headers, json={
        "price": new_price
    })
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "success"

    # 3. Verify the change is reflected
    updated_res = client.get("/api/catering/catalog", headers=admin_headers)
    updated_item = next((i for i in updated_res.json()["data"] if i["id"] == item_id), None)
    assert updated_item is not None
    assert updated_item["price"] == new_price


# ── Lead Status Update (US4: Centralized Lead Tracking) ─────────────────────

def test_update_lead_status_visitor_block(client, visitor_headers):
    """Visitors must not be able to update lead pipeline status"""
    response = client.put("/api/catering/leads/1/status", headers=visitor_headers, json={
        "status": "Lost"
    })
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_update_lead_status_success(client, admin_headers):
    """Admin can move a lead through the pipeline (US4)"""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status)
            VALUES (301, 1, 1, 'New Lead')
        """)
        conn.commit()
    finally:
        conn.close()

    response = client.put("/api/catering/leads/301/status", headers=admin_headers, json={
        "status": "Lost"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT status FROM SALES_LEADS WHERE id = 301")
        assert cur.fetchone()["status"] == "Lost"
    finally:
        conn.close()


# ── Admin Menu Update (US5: Menu Change Version Control) ────────────────────

def test_admin_update_menu_visitor_block(client, visitor_headers):
    """Visitors must not be able to update a customer menu via the admin route"""
    response = client.put("/api/catering/leads/1/menu", headers=visitor_headers, json={
        "total_bill_amount": 1000.0,
        "menu_data": {}
    })
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_admin_update_menu_increments_version(client, admin_headers):
    """Admin menu update creates a new version instead of overwriting (US5)"""
    from datetime import datetime
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status)
            VALUES (302, 1, 1, 'Confirmed')
        """)
        cur.execute("""
            INSERT OR REPLACE INTO CATERING_ORDERS (id, lead_id, total_bill_amount)
            VALUES (302, 302, 50000)
        """)
        # Seed version 1 using correct MENU_VERSIONS schema: order_id, version_number, menu_json, saved_at
        cur.execute("""
            INSERT OR IGNORE INTO MENU_VERSIONS (order_id, version_number, menu_json, saved_at)
            VALUES (302, 1, '{}', ?)
        """, (datetime.utcnow().isoformat(),))
        conn.commit()
    finally:
        conn.close()

    response = client.put("/api/catering/leads/302/menu", headers=admin_headers, json={
        "total_bill_amount": 55000.0,
        "menu_data": {"Dessert": [{"item_name": "Gulab Jamun", "quantity": "5kg"}]}
    })
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Verify version 2 was created
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT MAX(version_number) as v FROM MENU_VERSIONS WHERE order_id = 302")
        assert cur.fetchone()["v"] >= 2
    finally:
        conn.close()


# ── Customer Orders (US1: Online Catering Cost Estimation) ───────────────────

def test_fetch_my_catering_orders_requires_auth(client):
    """Unauthenticated users cannot view their catering orders"""
    response = client.get("/api/catering/my-orders")
    assert response.status_code == 401

def test_fetch_my_catering_orders_success(client, visitor_headers):
    """Logged-in customer can view their catering orders list"""
    response = client.get("/api/catering/my-orders", headers=visitor_headers)
    assert response.status_code == 200
    data = response.json()
    assert "data" in data or type(data) is list


# ── Cancel My Catering Order ─────────────────────────────────────────────────

def test_cancel_my_catering_order_success(client, visitor_headers):
    """Customer can cancel their own active catering order"""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM USERS WHERE phone_number = '9998887777'")
        row = cur.fetchone()
        visitor_id = row[0] if type(row) is tuple else row["id"]
        cur.execute("""
            INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status)
            VALUES (303, ?, 1, 'Estimation Accepted')
        """, (visitor_id,))
        cur.execute("""
            INSERT OR REPLACE INTO CATERING_ORDERS (id, lead_id, total_bill_amount)
            VALUES (303, 303, 20000)
        """)
        conn.commit()
    finally:
        conn.close()

    response = client.delete("/api/catering/my-orders/303", headers=visitor_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_cancel_my_catering_order_wrong_owner(client, visitor_headers):
    """Customer cannot cancel an order that belongs to a different user"""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status)
            VALUES (304, 9999, 1, 'Estimation Accepted')
        """)
        cur.execute("""
            INSERT OR REPLACE INTO CATERING_ORDERS (id, lead_id, total_bill_amount)
            VALUES (304, 304, 20000)
        """)
        conn.commit()
    finally:
        conn.close()

    response = client.delete("/api/catering/my-orders/304", headers=visitor_headers)
    assert response.status_code in [403, 404]


# ── Admin Delete Order ────────────────────────────────────────────────────────

def test_delete_catering_order_visitor_block(client, visitor_headers):
    """Visitors must not be able to delete confirmed orders"""
    response = client.delete("/api/catering/orders/1", headers=visitor_headers)
    assert response.status_code == 403
    assert "Admin privileges required" in response.json()["detail"]

def test_delete_catering_order_success(client, admin_headers):
    """Admin can delete a confirmed order, wiping menu versions and marking lead Cancelled"""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status)
            VALUES (305, 1, 1, 'Confirmed')
        """)
        cur.execute("""
            INSERT OR REPLACE INTO CATERING_ORDERS (id, lead_id, total_bill_amount)
            VALUES (305, 305, 75000)
        """)
        conn.commit()
    finally:
        conn.close()

    response = client.delete("/api/catering/orders/305", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT status FROM SALES_LEADS WHERE id = 305")
        assert cur.fetchone()["status"] == "Cancelled"
    finally:
        conn.close()


# ── Archive (US4: Centralized Lead Tracking) ─────────────────────────────────

def test_archive_lead_visitor_block(client, visitor_headers):
    """Visitors must not be able to archive leads"""
    response = client.patch("/api/catering/leads/1/archive", headers=visitor_headers)
    assert response.status_code == 403

def test_archive_lead_success(client, admin_headers):
    """Admin can archive a lead to hide it from the active dashboard (US4)"""
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT OR REPLACE INTO SALES_LEADS (id, user_id, function_id, status)
            VALUES (306, 1, 1, 'Completed')
        """)
        conn.commit()
    finally:
        conn.close()

    response = client.patch("/api/catering/leads/306/archive", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_fetch_archived_leads_visitor_block(client, visitor_headers):
    """Visitors must not be able to view the archive"""
    response = client.get("/api/catering/admin/leads/archived", headers=visitor_headers)
    assert response.status_code == 403

def test_fetch_archived_leads_success(client, admin_headers):
    """Admin can retrieve all archived catering leads (US4)"""
    response = client.get("/api/catering/admin/leads/archived", headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert type(data) is list or "data" in data