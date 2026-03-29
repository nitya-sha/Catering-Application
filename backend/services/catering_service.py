from database import get_db_connection
from datetime import datetime, timedelta
import json

def get_all_functions() -> dict:
    """Fetches all catering functions from the database."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Fetch all functions ordered by their ID
    cur.execute("SELECT id, function_name FROM CATERING_FUNCTIONS ORDER BY id ASC")
    rows = cur.fetchall()
    
    # Convert the SQLite rows into a list of Python dictionaries
    functions_list = []
    for row in rows:
        functions_list.append({
            "id": row["id"],
            "function_name": row["function_name"]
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

    # Find the very first day of the event
    earliest_date = min(parsed_dates)
    today = datetime.now().date()
    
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

    # Check if ANY of the requested dates overlap with confirmed dates
    requested_dates_set = set(dates_list)
    if requested_dates_set.intersection(confirmed_dates_set):
        conn.close()
        return {
            "status": "unavailable",
            "message": "We are so sorry, but Sri Caterers is already fully booked on one or more of your requested dates. We would love to serve you on a different occasion!"
        }

    # 4. Sri Caterers is available! Save the multi-day Lead
    # Generate a dynamic JSON list for however many days they requested
    event_details_list = [{"event_name": f"Day {i+1}", "event_date": d} for i, d in enumerate(dates_list)]
    event_details_json = json.dumps(event_details_list)
    
    cur.execute("""
        INSERT INTO SALES_LEADS (user_id, function_id, event_details, status)
        VALUES (?, ?, ?, 'New Lead')
    """, (user_id, function_id, event_details_json))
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

        # Initialize the category block if it doesn't exist yet
        if cat not in categorized_menu:
            categorized_menu[cat] = {
                "items": [],             # For items without a sub-category
                "sub_categories": {}     # For items with a sub-category
            }

        # Build the item object
        item_data = {
            "id": item["id"],
            "item_name": item["item_name"],
            "price": item["price"],
            "is_mandatory": bool(item["is_mandatory"]),
            "is_default_selection": bool(item["is_default_selection"])
        }

        # Route the item to the correct bucket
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
    amount_paid: float
) -> dict:
    """
    Creates the official Catering Order, saves the Version 1 Menu, 
    and logs the initial payment if applicable.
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
        
        # Grab the newly created Order ID
        order_id = cur.lastrowid
        
        # 3. Save the Menu Version (Version 1)
        current_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        menu_json_string = json.dumps(menu_data)
        
        cur.execute("""
            INSERT INTO MENU_VERSIONS (order_id, version_number, menu_json, saved_at)
            VALUES (?, 1, ?, ?)
        """, (order_id, menu_json_string, current_timestamp))
        
        # 4. Handle Payment Details (if payment was made)
        if payment_made and amount_paid > 0:
            cur.execute("""
                INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
                VALUES ('Catering', ?, ?, 'Gateway Payment', ?)
            """, (order_id, amount_paid, current_timestamp))
            
        # 5. Update the Sales Lead Status (Optional but highly recommended)
        cur.execute("""
            UPDATE SALES_LEADS 
            SET status = 'Estimation Submitted' 
            WHERE id = ?
        """, (lead_id,))

        # Commit all these changes as a single transaction
        conn.commit()
        
    except Exception as e:
        # If anything goes wrong, rollback all changes so the database isn't corrupted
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