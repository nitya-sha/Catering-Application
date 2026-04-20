from database import get_db_connection
from datetime import datetime, timedelta, timezone
from security import get_password_hash
import json

# Define IST Timezone globally for consistent use across all functions
IST = timezone(timedelta(hours=5, minutes=30))

def get_all_functions() -> dict:
    """Fetches all catering functions from the database, including multi-day flags and remarks."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Fetch all functions including the new columns ordered by their ID
    cur.execute("SELECT id, function_name, is_multi_day, remarks FROM CATERING_FUNCTIONS ORDER BY id ASC")
    rows = cur.fetchall()
    
    # Convert the SQLite rows into a list of Python dictionaries
    functions_list = []
    for row in rows:
        functions_list.append({
            "id": row["id"],
            "function_name": row["function_name"],
            "is_multi_day": bool(row["is_multi_day"]), # Convert 1/0 to True/False
            "remarks": row["remarks"]
        })
        
    conn.close()
    
    return {
        "status": "success",
        "data": functions_list
    }

def process_function_inquiry(phone_number: str, function_id: int, dates_list: list) -> dict:
    """
    Checks the 15-day rule against the earliest date, verifies availability for all dates, 
    creates a New Lead, and returns the pre-selected menu.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Look up the user ID
    cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
    user = cur.fetchone()
    if not user:
        conn.close()
        return {"status": "error", "message": "User not found. Please log in first."}
    user_id = user["id"]

    # 2. Parse Dates & Check the 15-Day Rule
    parsed_dates = []
    try:
        for date_str in dates_list:
            parsed_dates.append(datetime.strptime(date_str, "%Y-%m-%d").date())
    except ValueError:
        conn.close()
        return {"status": "error", "message": "Invalid date format. Please use YYYY-MM-DD."}

    earliest_date = min(parsed_dates)
    # Use IST for checking "today" as well to prevent midnight crossover bugs
    today = datetime.now(IST).date()
    
    if (earliest_date - today).days <= 15:
        conn.close()
        return {
            "status": "warning",
            "message": "Sri Caterers cannot provide an instant online estimate for functions starting within the next 15 days. Please contact +919789899971 for a Direct Service Alignment Session."
        }

    # 3. Check Availability across ALL requested dates
    cur.execute("SELECT event_details FROM SALES_LEADS WHERE status = 'Confirmed'")
    confirmed_leads = cur.fetchall()

    confirmed_dates_set = set()
    for lead in confirmed_leads:
        details = lead["event_details"]
        if details:
            try:
                events = json.loads(details)
                for event in events:
                    if "event_date" in event:
                        confirmed_dates_set.add(event["event_date"])
            except json.JSONDecodeError:
                continue

    requested_dates_set = set(dates_list)
    if requested_dates_set.intersection(confirmed_dates_set):
        conn.close()
        return {
            "status": "unavailable",
            "message": "We are so sorry, but Sri Caterers is already fully booked on one or more of your requested dates. We would love to serve you on a different occasion!"
        }

    # 4. Sri Caterers is available! Save the multi-day Lead
    event_details_list = [{"event_name": f"Day {i+1}", "event_date": d} for i, d in enumerate(dates_list)]
    event_details_json = json.dumps(event_details_list)
    
    # Explicitly capture the current IST time
    created_at_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
    
    # UPDATED SQL: Injecting created_at explicitly
    cur.execute("""
        INSERT INTO SALES_LEADS (user_id, function_id, event_details, status, created_at)
        VALUES (?, ?, ?, 'New Lead', ?)
    """, (user_id, function_id, event_details_json, created_at_ist))
    lead_id = cur.lastrowid

    # 5. Fetch Function Name and Menu
    cur.execute("SELECT function_name FROM CATERING_FUNCTIONS WHERE id = ?", (function_id,))
    func_row = cur.fetchone()
    function_name = func_row["function_name"] if func_row else "your event"

    cur.execute("""
        SELECT c.id, c.item_name, c.course_category, c.sub_category, c.price, c.is_mandatory, m.is_default_selection
        FROM CATERING_MENU_CATALOG c
        JOIN FUNCTION_MENU_MAPPING m ON c.id = m.menu_item_id
        WHERE m.function_id = ?
    """, (function_id,))
    menu_items = cur.fetchall()

    # 6. Format the Menu Safely for the Frontend
    categorized_menu = {}
    for item in menu_items:
        cat = item["course_category"]
        sub_cat = item["sub_category"]

        if cat not in categorized_menu:
            categorized_menu[cat] = {
                "items": [],
                "sub_categories": {}
            }

        item_data = {
            "id": item["id"],
            "item_name": item["item_name"],
            "price": item["price"],
            "is_mandatory": bool(item["is_mandatory"]),
            "is_default_selection": bool(item["is_default_selection"])
        }

        if not sub_cat or sub_cat.strip() == "":
            categorized_menu[cat]["items"].append(item_data)
        else:
            if sub_cat not in categorized_menu[cat]["sub_categories"]:
                categorized_menu[cat]["sub_categories"][sub_cat] = []
            categorized_menu[cat]["sub_categories"][sub_cat].append(item_data)

    conn.commit()
    conn.close()

    return {
        "status": "success",
        "message": f"Sri Caterers is ready to serve you for your {function_name}!",
        "lead_id": lead_id,
        "menu": categorized_menu
    }


def submit_catering_estimation(
    lead_id: int, 
    total_bill_amount: float, 
    menu_data: dict, 
    payment_made: bool, 
    amount_paid: float,
    payment_type: str = "Gateway Payment"  # NEW: Added parameter with default
) -> dict:
    """
    Creates the official Catering Order, saves the Version 1 Menu, 
    and logs the initial payment if applicable. Updates lead to 'Confirmed' if paid.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Check if an order already exists for this lead
        cur.execute("SELECT id FROM CATERING_ORDERS WHERE lead_id = ?", (lead_id,))
        existing_order = cur.fetchone()
        
        if existing_order:
            conn.close()
            return {
                "status": "error", 
                "message": "An order has already been created for this lead."
            }

        # 2. Create the new Catering Order
        cur.execute("""
            INSERT INTO CATERING_ORDERS (lead_id, total_bill_amount, is_frozen)
            VALUES (?, ?, 0)
        """, (lead_id, total_bill_amount))
        
        order_id = cur.lastrowid
        
        # 3. Save the Menu Version (Version 1) using Explicit IST
        current_timestamp = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
        menu_json_string = json.dumps(menu_data)
        
        cur.execute("""
            INSERT INTO MENU_VERSIONS (order_id, version_number, menu_json, saved_at)
            VALUES (?, 1, ?, ?)
        """, (order_id, menu_json_string, current_timestamp))
        
        # 4 & 5. Handle Payment Details AND Status Update
        if payment_made and amount_paid > 0:
            # UPDATED: Use the dynamic payment_type parameter
            cur.execute("""
                INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
                VALUES ('Catering', ?, ?, ?, ?)
            """, (order_id, amount_paid, payment_type, current_timestamp))
            
            # Update the Sales Lead Status to Confirmed ONLY if payment is made
            cur.execute("""
                UPDATE SALES_LEADS 
                SET status = 'Confirmed' 
                WHERE id = ?
            """, (lead_id,))
        else:
            # If the admin submits an estimation without payment, upgrade status to 'Estimation Accepted'
            cur.execute("""
                UPDATE SALES_LEADS 
                SET status = 'Estimation Accepted' 
                WHERE id = ?
            """, (lead_id,))

        conn.commit()
        
    except Exception as e:
        conn.rollback()
        return {
            "status": "error",
            "message": f"An error occurred while saving the estimation: {str(e)}"
        }
    finally:
        conn.close()

    return {
        "status": "success",
        "message": "Estimation submitted and order successfully generated!",
        "order_id": order_id
    }

def get_archived_leads() -> dict:
    """Fetches all leads whose status is 'Archived' for the admin Archive tab."""
    conn = get_db_connection()
    cur = conn.cursor()
    query = """
        SELECT
            sl.id AS lead_id,
            u.name AS customer_name,
            u.phone_number,
            cf.function_name,
            sl.event_details,
            sl.status,
            sl.created_at,
            co.id AS order_id,
            co.total_bill_amount,
            mv.menu_json,
            COALESCE(p.total_paid, 0) AS total_paid_amount
        FROM SALES_LEADS sl
        JOIN USERS u ON sl.user_id = u.id
        JOIN CATERING_FUNCTIONS cf ON sl.function_id = cf.id
        LEFT JOIN CATERING_ORDERS co ON sl.id = co.lead_id
        LEFT JOIN (
            SELECT order_id, MAX(version_number) as max_version
            FROM MENU_VERSIONS GROUP BY order_id
        ) latest_mv ON co.id = latest_mv.order_id
        LEFT JOIN MENU_VERSIONS mv ON co.id = mv.order_id AND mv.version_number = latest_mv.max_version
        LEFT JOIN (
            SELECT reference_order_id, SUM(amount_paid) as total_paid
            FROM PAYMENTS WHERE order_type = 'Catering' GROUP BY reference_order_id
        ) p ON co.id = p.reference_order_id
        WHERE sl.status = 'Archived'
        ORDER BY sl.id DESC
    """
    cur.execute(query)
    rows = cur.fetchall()
    data = []
    for row in rows:
        start_date = end_date = None
        if row["event_details"]:
            try:
                events = json.loads(row["event_details"])
                dates = sorted(e["event_date"] for e in events if "event_date" in e)
                if dates:
                    start_date, end_date = dates[0], dates[-1]
            except json.JSONDecodeError:
                pass
        menu_data = None
        if row["menu_json"]:
            try:
                menu_data = json.loads(row["menu_json"])
            except json.JSONDecodeError:
                pass
        total_estimate = row["total_bill_amount"] or 0.0
        amount_paid = row["total_paid_amount"]
        data.append({
            "id": row["lead_id"],
            "order_id": row["order_id"],
            "customer_name": row["customer_name"],
            "phone": row["phone_number"],
            "function_type": row["function_name"],
            "start_date": start_date,
            "end_date": end_date,
            "status": row["status"],
            "created_at": row["created_at"],
            "menu_data": menu_data,
            "total_estimate": total_estimate,
            "amount_paid": amount_paid,
            "payment_made": amount_paid > 0,
        })
    conn.close()
    return {"status": "success", "data": data}


def archive_catering_lead(lead_id: int) -> dict:
    """Soft-deletes a catering lead by setting its status to 'Archived'."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM SALES_LEADS WHERE id = ?", (lead_id,))
        if not cur.fetchone():
            return {"status": "not_found", "message": f"Lead {lead_id} not found."}
        cur.execute("UPDATE SALES_LEADS SET status = 'Archived' WHERE id = ?", (lead_id,))
        conn.commit()
        return {"status": "success", "message": f"Lead {lead_id} archived."}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


def get_all_admin_leads() -> dict:
    """
    Fetches all leads/orders for the Admin Dashboard, including customer details,
    dates, billing amounts, the LATEST saved menu data, and aggregated payment details.
    Includes the IST created_at timestamp for chronological sorting.
    Excludes archived leads.
    """
    conn = get_db_connection()
    cur = conn.cursor()

    query = """
        SELECT
            sl.id AS lead_id,
            u.name AS customer_name,
            u.phone_number,
            cf.function_name,
            sl.event_details,
            sl.status,
            sl.created_at,  -- NEW: Pulling the explicit IST creation time
            co.id AS order_id,
            co.total_bill_amount,
            mv.menu_json,
            COALESCE(p.total_paid, 0) AS total_paid_amount
        FROM SALES_LEADS sl
        JOIN USERS u ON sl.user_id = u.id
        JOIN CATERING_FUNCTIONS cf ON sl.function_id = cf.id
        LEFT JOIN CATERING_ORDERS co ON sl.id = co.lead_id

        LEFT JOIN (
            SELECT order_id, MAX(version_number) as max_version
            FROM MENU_VERSIONS
            GROUP BY order_id
        ) latest_mv ON co.id = latest_mv.order_id

        LEFT JOIN MENU_VERSIONS mv ON co.id = mv.order_id AND mv.version_number = latest_mv.max_version

        LEFT JOIN (
            SELECT reference_order_id, SUM(amount_paid) as total_paid
            FROM PAYMENTS
            WHERE order_type = 'Catering'
            GROUP BY reference_order_id
        ) p ON co.id = p.reference_order_id
        WHERE sl.status != 'Archived'
        ORDER BY sl.id DESC
    """
    cur.execute(query)
    rows = cur.fetchall()
    
    admin_dashboard_data = []
    
    for row in rows:
        # 1. Parse Event Details
        start_date = None
        end_date = None
        event_details_str = row["event_details"]
        
        if event_details_str:
            try:
                events = json.loads(event_details_str)
                dates = [event["event_date"] for event in events if "event_date" in event]
                if dates:
                    dates.sort()
                    start_date = dates[0]
                    end_date = dates[-1]
            except json.JSONDecodeError:
                pass 

        # 2. Parse Menu JSON
        menu_data = None
        if row["menu_json"]:
            try:
                menu_data = json.loads(row["menu_json"])
            except json.JSONDecodeError:
                pass

        # 3. Calculate Financials safely
        total_estimate = row["total_bill_amount"] if row["total_bill_amount"] is not None else 0.0
        amount_paid = row["total_paid_amount"]
        print("Amount Paid", amount_paid)
        payment_made = amount_paid > 0

        # 4. Construct Payload
        admin_dashboard_data.append({
            "id": row["lead_id"], 
            "order_id": row["order_id"], 
            "customer_name": row["customer_name"],
            "phone": row["phone_number"],
            "function_type": row["function_name"],
            "start_date": start_date,
            "end_date": end_date,
            "status": row["status"],
            "created_at": row["created_at"], # NEW: Added to payload
            "menu_data": menu_data,
            "total_estimate": total_estimate,
            "amount_paid": amount_paid,
            "payment_made": payment_made
        })
        
    conn.close()
    
    return {
        "status": "success",
        "data": admin_dashboard_data
    }


def get_user_leads(phone_number: str) -> dict:
    """
    Fetches all leads/orders strictly for the logged-in user, including financials 
    and the LATEST menu data. Includes the IST created_at timestamp.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    query = """
        SELECT 
            sl.id AS lead_id,
            u.name AS customer_name,
            u.phone_number,
            cf.function_name,
            sl.event_details,
            sl.status,
            sl.created_at,  -- NEW: Pulling the explicit IST creation time
            co.id AS order_id,
            co.total_bill_amount,
            mv.menu_json,
            COALESCE(p.total_paid, 0) AS total_paid_amount
        FROM SALES_LEADS sl
        JOIN USERS u ON sl.user_id = u.id
        JOIN CATERING_FUNCTIONS cf ON sl.function_id = cf.id
        LEFT JOIN CATERING_ORDERS co ON sl.id = co.lead_id
        
        LEFT JOIN (
            SELECT order_id, MAX(version_number) as max_version
            FROM MENU_VERSIONS
            GROUP BY order_id
        ) latest_mv ON co.id = latest_mv.order_id
        
        LEFT JOIN MENU_VERSIONS mv ON co.id = mv.order_id AND mv.version_number = latest_mv.max_version
        
        LEFT JOIN (
            SELECT reference_order_id, SUM(amount_paid) as total_paid
            FROM PAYMENTS
            WHERE order_type = 'Catering'
            GROUP BY reference_order_id
        ) p ON co.id = p.reference_order_id
        WHERE u.phone_number = ?
        ORDER BY sl.id DESC
    """
    cur.execute(query, (phone_number,))
    rows = cur.fetchall()
    
    user_orders_data = []
    
    for row in rows:
        # 1. Parse Event Details
        start_date = None
        end_date = None
        event_details_str = row["event_details"]
        
        if event_details_str:
            try:
                events = json.loads(event_details_str)
                dates = [event["event_date"] for event in events if "event_date" in event]
                if dates:
                    dates.sort()
                    start_date = dates[0]
                    end_date = dates[-1]
            except json.JSONDecodeError:
                pass

        # 2. Parse Menu JSON
        menu_data = None
        if row["menu_json"]:
            try:
                menu_data = json.loads(row["menu_json"])
            except json.JSONDecodeError:
                pass

        # 3. Calculate Financials safely
        total_estimate = row["total_bill_amount"] if row["total_bill_amount"] is not None else 0.0
        amount_paid = row["total_paid_amount"]
        payment_made = amount_paid > 0

        # 4. Construct Payload
        user_orders_data.append({
            "id": row["lead_id"],
            "order_id": row["order_id"],
            "customer_name": row["customer_name"],
            "phone": row["phone_number"],
            "function_type": row["function_name"],
            "start_date": start_date,
            "end_date": end_date,
            "status": row["status"],
            "created_at": row["created_at"], # NEW: Added to payload
            "menu_data": menu_data,
            "total_estimate": total_estimate,
            "amount_paid": amount_paid,
            "payment_made": payment_made
        })
        
    conn.close()
    
    return {
        "status": "success",
        "data": user_orders_data
    }

def update_lead_status(lead_id: int, new_status: str) -> dict:
    """
    Updates the status of a specific Sales Lead/Order in the database.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Verify the lead exists
    cur.execute("SELECT id FROM SALES_LEADS WHERE id = ?", (lead_id,))
    lead = cur.fetchone()
    
    if not lead:
        conn.close()
        return {
            "status": "error",
            "message": f"Lead with ID {lead_id} not found."
        }
        
    # 2. Update the status
    cur.execute("""
        UPDATE SALES_LEADS 
        SET status = ? 
        WHERE id = ?
    """, (new_status, lead_id))
    
    conn.commit()
    conn.close()
    
    return {
        "status": "success",
        "message": f"Order status successfully updated to '{new_status}'."
    }

def update_lead_menu(lead_id: int, total_bill_amount: float, menu_data: dict) -> dict:
    """
    Updates the total bill amount for an order and saves a new version of the menu.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Verify that an order actually exists for this lead
        cur.execute("SELECT id FROM CATERING_ORDERS WHERE lead_id = ?", (lead_id,))
        order = cur.fetchone()
        
        if not order:
            conn.close()
            return {
                "status": "error",
                "message": "No estimation/order found for this lead. Cannot update menu."
            }
            
        order_id = order["id"]

        # 2. Update the total bill amount in the Orders table
        cur.execute("""
            UPDATE CATERING_ORDERS 
            SET total_bill_amount = ? 
            WHERE id = ?
        """, (total_bill_amount, order_id))
        
        # 3. Determine the next version number
        cur.execute("SELECT MAX(version_number) as max_version FROM MENU_VERSIONS WHERE order_id = ?", (order_id,))
        row = cur.fetchone()
        next_version = (row["max_version"] or 0) + 1
        
        # 4. Save the new Menu Version using Explicit IST
        current_timestamp = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
        menu_json_string = json.dumps(menu_data)
        
        cur.execute("""
            INSERT INTO MENU_VERSIONS (order_id, version_number, menu_json, saved_at)
            VALUES (?, ?, ?, ?)
        """, (order_id, next_version, menu_json_string, current_timestamp))
        
        # Commit the transaction
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        return {
            "status": "error",
            "message": f"An error occurred while updating the menu: {str(e)}"
        }
    finally:
        conn.close()
        
    return {
        "status": "success",
        "message": f"Menu successfully updated and saved as Version {next_version}!",
        "new_version": next_version
    }

def delete_catering_order(order_id: int) -> dict:
    """
    Deletes a catering order and cascades the deletion to its menu versions.
    Updates the parent Sales Lead status to 'Cancelled'.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Find the parent Lead ID before we delete the order
        cur.execute("SELECT lead_id FROM CATERING_ORDERS WHERE id = ?", (order_id,))
        order = cur.fetchone()
        
        if not order:
            conn.close()
            return {
                "status": "error",
                "message": f"Order with ID {order_id} not found."
            }
            
        lead_id = order["lead_id"]

        # 2. Update the parent Sales Lead status
        cur.execute("""
            UPDATE SALES_LEADS 
            SET status = 'Cancelled' 
            WHERE id = ?
        """, (lead_id,))
        
        # 3. Delete the Order (SQLite ON DELETE CASCADE will automatically delete the Menu Versions)
        cur.execute("DELETE FROM CATERING_ORDERS WHERE id = ?", (order_id,))
        
        # Commit the transaction
        conn.commit()
        
    except Exception as e:
        # Revert changes if anything breaks
        conn.rollback()
        return {
            "status": "error",
            "message": f"An error occurred while deleting the order: {str(e)}"
        }
    finally:
        conn.close()
        
    return {
        "status": "success",
        "message": f"Order {order_id} successfully deleted. The original lead has been marked as Cancelled."
    }


def cancel_user_order(phone_number: str, order_id: int) -> dict:
    """
    Allows a customer to cancel their own order. 
    Strictly verifies ownership before cascading the deletion.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Verify the order exists AND belongs to this specific user
        cur.execute("""
            SELECT co.id, co.lead_id 
            FROM CATERING_ORDERS co
            JOIN SALES_LEADS sl ON co.lead_id = sl.id
            JOIN USERS u ON sl.user_id = u.id
            WHERE co.id = ? AND u.phone_number = ?
        """, (order_id, phone_number))
        
        order = cur.fetchone()
        
        if not order:
            conn.close()
            return {
                "status": "error",
                "message": "Order not found, or you do not have permission to cancel it."
            }
            
        lead_id = order["lead_id"]

        # 2. Update the parent Sales Lead status
        cur.execute("""
            UPDATE SALES_LEADS 
            SET status = 'Cancelled' 
            WHERE id = ?
        """, (lead_id,))
        
        # 3. Delete the Order (SQLite ON DELETE CASCADE handles the menus)
        cur.execute("DELETE FROM CATERING_ORDERS WHERE id = ?", (order_id,))
        
        # Commit the transaction
        conn.commit()
        
    except Exception as e:
        conn.rollback()
        return {
            "status": "error",
            "message": f"An error occurred while cancelling your order: {str(e)}"
        }
    finally:
        conn.close()
        
    return {
        "status": "success",
        "message": "Your order has been successfully cancelled."
    }


def add_menu_item(item_data: dict) -> dict:
    """Adds a completely new item to the global catering catalog."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            INSERT INTO CATERING_MENU_CATALOG 
            (item_name, course_category, sub_category, price, is_mandatory, is_available)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            item_data['item_name'],
            item_data['course_category'],
            item_data.get('sub_category', ''),
            item_data.get('price', 0.0),
            item_data.get('is_mandatory', False),
            item_data.get('is_available', True)
        ))
        item_id = cur.lastrowid
        conn.commit()
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not add item: {str(e)}"}
    finally:
        conn.close()
        
    return {"status": "success", "message": "Item added to catalog.", "item_id": item_id}

def update_catalog_item(item_id: int, updates: dict) -> dict:
    """Dynamically updates specific fields of a catalog item (e.g., availability or price)."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Build a dynamic SQL query based on what fields were sent
    fields = []
    values = []
    for key, value in updates.items():
        # Prevent updating the ID
        if key != "id":
            fields.append(f"{key} = ?")
            values.append(value)
    
    if not fields:
        conn.close()
        return {"status": "error", "message": "No fields provided for update."}
    
    values.append(item_id)
    query = f"UPDATE CATERING_MENU_CATALOG SET {', '.join(fields)} WHERE id = ?"
    
    try:
        cur.execute(query, values)
        if cur.rowcount == 0:
            conn.close()
            return {"status": "error", "message": "Item not found."}
        conn.commit()
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Update failed: {str(e)}"}
    finally:
        conn.close()
        
    return {"status": "success", "message": "Catalog item updated successfully."}


def get_analytics_data() -> dict:
    """
    Fetches aggregated monthly revenue and monthly enquiries for the admin dashboard.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    monthly_revenue = []
    monthly_enquiries = []
    
    try:
        # --- 1. Calculate Monthly Revenue ---
        # We group by the year-month of the payment_date in the PAYMENTS table
        cur.execute("""
            SELECT strftime('%Y-%m', payment_date) AS month_val, SUM(amount_paid) AS total_amount
            FROM PAYMENTS
            WHERE order_type = 'Catering' AND payment_date IS NOT NULL
            GROUP BY month_val
            ORDER BY month_val ASC
        """)
        revenue_rows = cur.fetchall()
        
        for row in revenue_rows:
            if row["month_val"]:
                # Convert '2026-01' to 'Jan 2026'
                dt = datetime.strptime(row["month_val"], "%Y-%m")
                monthly_revenue.append({
                    "month": dt.strftime("%b %Y"),
                    "amount": float(row["total_amount"])
                })

        # --- 2. Calculate Monthly Enquiries ---
        # We group by the year-month of the created_at timestamp in the SALES_LEADS table
        cur.execute("""
            SELECT strftime('%Y-%m', created_at) AS month_val, COUNT(id) AS lead_count
            FROM SALES_LEADS
            WHERE created_at IS NOT NULL
            GROUP BY month_val
            ORDER BY month_val ASC
        """)
        enquiry_rows = cur.fetchall()
        
        for row in enquiry_rows:
            if row["month_val"]:
                # Convert '2026-01' to 'Jan 2026'
                dt = datetime.strptime(row["month_val"], "%Y-%m")
                monthly_enquiries.append({
                    "month": dt.strftime("%b %Y"),
                    "count": int(row["lead_count"])
                })
                
        conn.close()
        
    except Exception as e:
        if conn:
            conn.close()
        return {
            "status": "error",
            "message": f"Could not fetch analytics data: {str(e)}"
        }

    # Return exactly the structure the frontend requested
    return {
        "status": "success",
        "data": {
            "monthly_revenue": monthly_revenue,
            "monthly_enquiries": monthly_enquiries
        }
    }

def get_full_catalog() -> dict:
    """
    Fetches the complete menu catalog for the Admin Menu Management tab.
    Replaces the static frontend data.json file.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            SELECT id, item_name, course_category, sub_category, price, is_available 
            FROM CATERING_MENU_CATALOG 
            ORDER BY course_category, sub_category, item_name
        """)
        rows = cur.fetchall()
        
        catalog_data = []
        for row in rows:
            catalog_data.append({
                "id": row["id"],
                "item_name": row["item_name"],
                "course_category": row["course_category"],
                # Safely handle null sub-categories by defaulting to empty string
                "sub_category": row["sub_category"] if row["sub_category"] else "",
                "price": float(row["price"] or 0.0),
                # SQLite stores booleans as 1 or 0; this converts them to True/False for JSON
                "is_available": bool(row["is_available"])
            })
            
    except Exception as e:
        conn.close()
        return {
            "status": "error",
            "message": f"Could not fetch the catalog: {str(e)}"
        }
        
    conn.close()
    
    return {
        "status": "success",
        "data": catalog_data
    }

def get_procurement_details(order_id: int) -> dict:
    """
    Fetches the saved procurement/shopping list details for a specific catering order,
    including material costs and the current delivery status.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("""
            SELECT id, order_id, shopping_list_text, total_material_cost, delivery_status
            FROM ORDER_PROCUREMENT
            WHERE order_id = ?
        """, (order_id,))
        row = cur.fetchone()
        
        if not row:
            return {
                "status": "not_found", 
                "message": f"Procurement details not found for order ID {order_id}."
            }
            
        procurement_data = {
            "id": row["id"],
            "order_id": row["order_id"],
            "shopping_list_text": row["shopping_list_text"],
            "total_material_cost": float(row["total_material_cost"] or 0.0),
            "delivery_status": row["delivery_status"]
        }
        
        return {
            "status": "success",
            "data": procurement_data
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Could not fetch procurement details: {str(e)}"}
    finally:
        conn.close()

def save_procurement_details(
    order_id: int, 
    shopping_list_text: str, 
    total_material_cost: float, 
    delivery_status: str
) -> dict:
    """
    Creates or updates the procurement shopping list for a catering order.
    """
    if delivery_status not in ["Pending", "Delivered"]:
        return {"status": "error", "message": "Invalid delivery status. Must be 'Pending' or 'Delivered'."}

    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Verify the catering order actually exists first
        cur.execute("SELECT id FROM CATERING_ORDERS WHERE id = ?", (order_id,))
        if not cur.fetchone():
            return {
                "status": "not_found", 
                "message": f"Catering order ID {order_id} does not exist."
            }
            
        # 2. Upsert (Insert or Update) the procurement details
        cur.execute("""
            INSERT INTO ORDER_PROCUREMENT (order_id, shopping_list_text, total_material_cost, delivery_status)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(order_id) DO UPDATE SET
                shopping_list_text = excluded.shopping_list_text,
                total_material_cost = excluded.total_material_cost,
                delivery_status = excluded.delivery_status
        """, (order_id, shopping_list_text, total_material_cost, delivery_status))
        
        conn.commit()
        return {
            "status": "success", 
            "message": "Procurement details saved successfully."
        }
        
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not save procurement details: {str(e)}"}
    finally:
        conn.close()


def modify_procurement_details(
    order_id: int, 
    shopping_list_text: str = None, 
    total_material_cost: float = None, 
    delivery_status: str = None
) -> dict:
    """
    Dynamically updates the procurement list for a catering order.
    Only updates the fields that are explicitly provided (Partial Update).
    """
    # Validate status if it was provided
    if delivery_status and delivery_status not in ["Pending", "Delivered"]:
        return {"status": "error", "message": "Invalid delivery status. Must be 'Pending' or 'Delivered'."}

    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Verify the procurement record actually exists first
        cur.execute("SELECT id FROM ORDER_PROCUREMENT WHERE order_id = ?", (order_id,))
        if not cur.fetchone():
            return {
                "status": "not_found", 
                "message": f"Procurement record not found for order ID {order_id}."
            }
            
        # 2. Dynamically build the UPDATE query
        update_clauses = []
        params = []
        
        if shopping_list_text is not None:
            update_clauses.append("shopping_list_text = ?")
            params.append(shopping_list_text)
            
        if total_material_cost is not None:
            update_clauses.append("total_material_cost = ?")
            params.append(total_material_cost)
            
        if delivery_status is not None:
            update_clauses.append("delivery_status = ?")
            params.append(delivery_status)
            
        # If the frontend sent an empty JSON body {}
        if not update_clauses:
            return {"status": "success", "message": "No changes requested."}
            
        # 3. Execute the dynamically built query
        params.append(order_id) # Add the WHERE clause parameter at the end
        query = f"UPDATE ORDER_PROCUREMENT SET {', '.join(update_clauses)} WHERE order_id = ?"
        
        cur.execute(query, params)
        conn.commit()
        
        return {
            "status": "success", 
            "message": "Procurement details updated successfully."
        }
        
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not update procurement details: {str(e)}"}
    finally:
        conn.close()

def process_catering_lead_payment(
    phone_number: str, 
    lead_id: int, 
    amount_paid: float, 
    payment_type: str = "Online Gateway"
) -> dict:
    """
    Processes a delayed payment for a catering lead.
    Logs the payment against the ORDER_ID and updates the lead status to 'Confirmed'.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Look up the user
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        if not user:
            return {"status": "error", "message": "User not found. Please log in."}
        user_id = user["id"]

        # 2. Verify the lead exists and belongs to the user
        cur.execute("SELECT status FROM SALES_LEADS WHERE id = ? AND user_id = ?", (lead_id, user_id))
        lead = cur.fetchone()
        
        if not lead:
            return {
                "status": "not_found", 
                "message": "Catering lead not found or you do not have permission to view it."
            }

        current_status = lead["status"]

        # 3. Prevent double-payments or paying for cancelled/completed leads
        if current_status in ["Confirmed", "Completed", "Cancelled"]:
            return {
                "status": "error", 
                "message": f"Payment cannot be processed. This order is currently '{current_status}'."
            }
            
        # 4. Fetch the specific Catering Order ID tied to this Lead
        cur.execute("SELECT id FROM CATERING_ORDERS WHERE lead_id = ?", (lead_id,))
        order = cur.fetchone()
        
        if not order:
            return {
                "status": "error", 
                "message": "No catering estimation/order found for this lead. Cannot process payment."
            }
            
        order_id = order["id"]

        # 5. Process the Payment against the ORDER_ID
        now_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
        
        cur.execute("""
            INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
            VALUES ('Catering', ?, ?, ?, ?)
        """, (order_id, amount_paid, payment_type, now_ist))

        # 6. Update the Lead Status
        cur.execute("UPDATE SALES_LEADS SET status = 'Confirmed' WHERE id = ?", (lead_id,))

        conn.commit()
        
        return {
            "status": "success", 
            "message": "Payment successful! Your catering order is now Confirmed."
        }
        
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not process payment: {str(e)}"}
    finally:
        conn.close()

def admin_add_catering_payment(
    lead_id: int, 
    amount_paid: float, 
    payment_type: str
) -> dict:
    """
    Admin override to manually log a payment for a catering lead.
    Forces the lead status to 'Confirmed' if it wasn't already.
    Logs the payment against the corresponding ORDER_ID.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Verify the lead exists
        cur.execute("SELECT id, status FROM SALES_LEADS WHERE id = ?", (lead_id,))
        lead = cur.fetchone()
        
        if not lead:
            return {"status": "not_found", "message": f"Catering lead ID {lead_id} not found."}

        # 2. Fetch the specific Catering Order ID tied to this Lead
        cur.execute("SELECT id FROM CATERING_ORDERS WHERE lead_id = ?", (lead_id,))
        order = cur.fetchone()
        
        if not order:
            return {
                "status": "error", 
                "message": "No catering estimation/order found for this lead. Cannot process payment."
            }
            
        order_id = order["id"]

        # 3. Process the Payment against the ORDER_ID
        now_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
        
        cur.execute("""
            INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
            VALUES ('Catering', ?, ?, ?, ?)
        """, (order_id, amount_paid, payment_type, now_ist))

        # 4. Upgrade Status (Only if it's not already Confirmed, Completed, or Cancelled)
        current_status = lead["status"]
        if current_status not in ["Confirmed", "Completed", "Cancelled"]:
            cur.execute("UPDATE SALES_LEADS SET status = 'Confirmed' WHERE id = ?", (lead_id,))

        conn.commit()
        
        # 5. Fetch the new total paid (using order_id) to return to the admin dashboard
        cur.execute("""
            SELECT SUM(amount_paid) as total_paid 
            FROM PAYMENTS 
            WHERE reference_order_id = ? AND order_type = 'Catering'
        """, (order_id,))
        total_paid = cur.fetchone()["total_paid"]
        
        return {
            "status": "success", 
            "message": f"Payment of Rs.{amount_paid} logged successfully.",
            "total_paid": float(total_paid)
        }
        
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not process admin payment: {str(e)}"}
    finally:
        conn.close()

def update_customer_menu(
    phone_number: str,
    lead_id: int,
    total_bill_amount: float,
    menu_data: dict
) -> dict:
    """
    User-facing menu update service.
    Enforces ownership and parses the JSON event_details to enforce the 15-day freeze.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Fetch user ID
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        if not user:
            return {"status": "error", "message": "User not found."}
        user_id = user["id"]

        # 2. Fetch Lead details (Expecting event_details to be your JSON string)
        cur.execute("SELECT user_id, event_details FROM SALES_LEADS WHERE id = ?", (lead_id,))
        lead = cur.fetchone()
        
        if not lead:
            return {"status": "not_found", "message": "Lead not found."}
            
        # 3. Security Check: strict ownership enforcement
        if lead["user_id"] != user_id:
            return {"status": "error", "message": "You do not have permission to edit this menu."}

        # 4. Business Rule: 15-Day Freeze via JSON parsing
        event_details_json = lead["event_details"]
        if event_details_json:
            event_details_list = json.loads(event_details_json)
            
            # Make sure the list isn't empty and has the date key
            if len(event_details_list) > 0 and "event_date" in event_details_list[0]:
                first_event_date_str = event_details_list[0]["event_date"]
                
                try:
                    event_date = datetime.strptime(first_event_date_str, "%Y-%m-%d").date()
                    now_ist = datetime.now(IST).date()
                    days_until_event = (event_date - now_ist).days
                    
                    if days_until_event <= 15:
                        return {
                            "status": "error", 
                            "message": "Menu changes are locked within 15 days of the event. Please contact the administrator for emergency changes."
                        }
                except ValueError:
                    # Failsafe if the date string is malformed
                    pass 

        # 5. Verify that an order/estimation actually exists
        cur.execute("SELECT id FROM CATERING_ORDERS WHERE lead_id = ?", (lead_id,))
        order = cur.fetchone()
        
        if not order:
            return {"status": "error", "message": "No estimation/order found for this lead."}
            
        order_id = order["id"]

        # 6. Update the total bill amount
        cur.execute("UPDATE CATERING_ORDERS SET total_bill_amount = ? WHERE id = ?", (total_bill_amount, order_id))
        
        # 7. Version control
        cur.execute("SELECT MAX(version_number) as max_version FROM MENU_VERSIONS WHERE order_id = ?", (order_id,))
        row = cur.fetchone()
        next_version = (row["max_version"] or 0) + 1
        
        current_timestamp = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
        menu_json_string = json.dumps(menu_data)
        
        cur.execute("""
            INSERT INTO MENU_VERSIONS (order_id, version_number, menu_json, saved_at)
            VALUES (?, ?, ?, ?)
        """, (order_id, next_version, menu_json_string, current_timestamp))
        
        conn.commit()
        
        return {
            "status": "success",
            "message": f"Menu successfully updated and saved as Version {next_version}!",
            "new_version": next_version
        }
        
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"An error occurred while updating the menu: {str(e)}"}
    finally:
        conn.close()





def process_admin_walk_in_inquiry(
    name: str, 
    phone_number: str, 
    function_id: int, 
    dates_list: list
) -> dict:
    """
    Admin override to create a lead for a walk-in customer.
    Auto-registers new customers. Bypasses the 15-day restriction.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Look up the user ID, or Create a New User Profile
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        
        if user:
            user_id = user["id"]
        else:
            # Generate default password: First 4 of name (padded if needed) + Last 4 of phone
            safe_name = name.replace(" ", "").lower()
            name_part = safe_name[:4].ljust(4, 'a') # pad with 'a' if name is < 4 chars
            phone_part = phone_number[-4:]
            raw_password = name_part + phone_part
            
            hashed_password = get_password_hash(raw_password)
            
            cur.execute("""
                INSERT INTO USERS (name, phone_number, password_hash, role) 
                VALUES (?, ?, ?, 'Visitor')
            """, (name, phone_number, hashed_password))
            user_id = cur.lastrowid

        # 2. Check Availability across ALL requested dates (Still required for Admins!)
        cur.execute("SELECT event_details FROM SALES_LEADS WHERE status = 'Confirmed'")
        confirmed_leads = cur.fetchall()

        confirmed_dates_set = set()
        for lead in confirmed_leads:
            details = lead["event_details"]
            if details:
                try:
                    events = json.loads(details)
                    for event in events:
                        if "event_date" in event:
                            confirmed_dates_set.add(event["event_date"])
                except json.JSONDecodeError:
                    continue

        requested_dates_set = set(dates_list)
        if requested_dates_set.intersection(confirmed_dates_set):
            return {
                "status": "unavailable",
                "message": "Warning: Sri Caterers is already fully booked on one or more of these dates. Please verify capacity before proceeding."
            }

        # 3. Create the multi-day Lead
        event_details_list = [{"event_name": f"Day {i+1}", "event_date": d} for i, d in enumerate(dates_list)]
        event_details_json = json.dumps(event_details_list)
        
        created_at_ist = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S")
        
        cur.execute("""
            INSERT INTO SALES_LEADS (user_id, function_id, event_details, status, created_at)
            VALUES (?, ?, ?, 'New Lead', ?)
        """, (user_id, function_id, event_details_json, created_at_ist))
        lead_id = cur.lastrowid

        # 4. Fetch Function Name and Menu
        cur.execute("SELECT function_name FROM CATERING_FUNCTIONS WHERE id = ?", (function_id,))
        func_row = cur.fetchone()
        function_name = func_row["function_name"] if func_row else "your event"

        cur.execute("""
            SELECT c.id, c.item_name, c.course_category, c.sub_category, c.price, c.is_mandatory, m.is_default_selection
            FROM CATERING_MENU_CATALOG c
            JOIN FUNCTION_MENU_MAPPING m ON c.id = m.menu_item_id
            WHERE m.function_id = ?
        """, (function_id,))
        menu_items = cur.fetchall()

        # 5. Format the Menu Safely for the Frontend
        categorized_menu = {}
        for item in menu_items:
            cat = item["course_category"]
            sub_cat = item["sub_category"]

            if cat not in categorized_menu:
                categorized_menu[cat] = {"items": [], "sub_categories": {}}

            item_data = {
                "id": item["id"],
                "item_name": item["item_name"],
                "price": item["price"],
                "is_mandatory": bool(item["is_mandatory"]),
                "is_default_selection": bool(item["is_default_selection"])
            }

            if not sub_cat or sub_cat.strip() == "":
                categorized_menu[cat]["items"].append(item_data)
            else:
                if sub_cat not in categorized_menu[cat]["sub_categories"]:
                    categorized_menu[cat]["sub_categories"][sub_cat] = []
                categorized_menu[cat]["sub_categories"][sub_cat].append(item_data)

        conn.commit()
        
        return {
            "status": "success",
            "message": f"Lead created successfully for {name}.",
            "lead_id": lead_id,
            "menu": categorized_menu,
            "user_id": user_id
        }

    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not create walk-in inquiry: {str(e)}"}
    finally:
        conn.close()

def update_function_inquiry(lead_id: int, phone_number: str, function_id: int, dates_list: list) -> dict:
    """
    Updates an existing lead instead of creating a new one.
    Re-runs the 15-day rule, checks availability, and regenerates the menu.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Verify User & Lead Ownership
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        if not user:
            return {"status": "error", "message": "User not found. Please log in first."}
        user_id = user["id"]

        cur.execute("SELECT status FROM SALES_LEADS WHERE id = ? AND user_id = ?", (lead_id, user_id))
        lead = cur.fetchone()
        
        if not lead:
            return {"status": "error", "message": "Lead not found or does not belong to this user."}
            
        # Optional safeguard: Prevent them from changing dates if the order is already locked in
        if lead["status"] not in ["New Lead", "Estimation Accepted"]:
             return {"status": "error", "message": "Cannot modify an order that is already confirmed or frozen."}

        # 2. Parse Dates & Check the 15-Day Rule
        parsed_dates = []
        try:
            for date_str in dates_list:
                parsed_dates.append(datetime.strptime(date_str, "%Y-%m-%d").date())
        except ValueError:
            return {"status": "error", "message": "Invalid date format. Please use YYYY-MM-DD."}

        earliest_date = min(parsed_dates)
        today = datetime.now(IST).date()
        
        if (earliest_date - today).days <= 15:
            return {
                "status": "warning",
                "message": "Sri Caterers cannot provide an instant online estimate for functions starting within the next 15 days. Please contact +919789899971 for a Direct Service Alignment Session."
            }

        # 3. Check Availability (CRITICAL: Ignore the current lead_id to prevent self-collision)
        cur.execute("SELECT event_details FROM SALES_LEADS WHERE status = 'Confirmed' AND id != ?", (lead_id,))
        confirmed_leads = cur.fetchall()

        confirmed_dates_set = set()
        for conf_lead in confirmed_leads:
            details = conf_lead["event_details"]
            if details:
                try:
                    events = json.loads(details)
                    for event in events:
                        if "event_date" in event:
                            confirmed_dates_set.add(event["event_date"])
                except json.JSONDecodeError:
                    continue

        requested_dates_set = set(dates_list)
        if requested_dates_set.intersection(confirmed_dates_set):
            return {
                "status": "unavailable",
                "message": "We are so sorry, but Sri Caterers is already fully booked on one or more of your requested dates. We would love to serve you on a different occasion!"
            }

        # 4. Update the existing Lead
        event_details_list = [{"event_name": f"Day {i+1}", "event_date": d} for i, d in enumerate(dates_list)]
        event_details_json = json.dumps(event_details_list)
        
        cur.execute("""
            UPDATE SALES_LEADS 
            SET function_id = ?, event_details = ?
            WHERE id = ?
        """, (function_id, event_details_json, lead_id))

        # 5. Fetch Function Name and Menu
        cur.execute("SELECT function_name FROM CATERING_FUNCTIONS WHERE id = ?", (function_id,))
        func_row = cur.fetchone()
        function_name = func_row["function_name"] if func_row else "your event"

        cur.execute("""
            SELECT c.id, c.item_name, c.course_category, c.sub_category, c.price, c.is_mandatory, m.is_default_selection
            FROM CATERING_MENU_CATALOG c
            JOIN FUNCTION_MENU_MAPPING m ON c.id = m.menu_item_id
            WHERE m.function_id = ?
        """, (function_id,))
        menu_items = cur.fetchall()

        # 6. Format the Menu Safely for the Frontend
        categorized_menu = {}
        for item in menu_items:
            cat = item["course_category"]
            sub_cat = item["sub_category"]

            if cat not in categorized_menu:
                categorized_menu[cat] = {"items": [], "sub_categories": {}}

            item_data = {
                "id": item["id"],
                "item_name": item["item_name"],
                "price": item["price"],
                "is_mandatory": bool(item["is_mandatory"]),
                "is_default_selection": bool(item["is_default_selection"])
            }

            if not sub_cat or sub_cat.strip() == "":
                categorized_menu[cat]["items"].append(item_data)
            else:
                if sub_cat not in categorized_menu[cat]["sub_categories"]:
                    categorized_menu[cat]["sub_categories"][sub_cat] = []
                categorized_menu[cat]["sub_categories"][sub_cat].append(item_data)

        conn.commit()

        return {
            "status": "success",
            "message": f"Details updated successfully for your {function_name}!",
            "lead_id": lead_id,
            "menu": categorized_menu
        }

    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"An error occurred: {str(e)}"}
    finally:
        conn.close()