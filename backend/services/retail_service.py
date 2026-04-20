from database import get_db_connection
from datetime import datetime, timedelta, timezone
import json
# Define IST Timezone for consistent order tracking
IST = timezone(timedelta(hours=5, minutes=30))

def create_retail_order(
    phone_number: str, 
    delivery_address: str, 
    cart_items: list, 
    payment_made: bool = False, 
    amount_paid: float = 0.0
) -> dict:
    """
    Processes the checkout. Safely calculates total cost from the database, 
    sets a 5-day delivery SLA, creates the order, and logs initial payments.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Authenticate & fetch user_id
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        if not user:
            return {"status": "error", "message": "User not found. Please log in."}
        user_id = user["id"]

        if not cart_items or len(cart_items) == 0:
            return {"status": "error", "message": "Your cart is empty!"}

        # 2. Securely calculate the total cost
        total_cost = 0.0
        validated_items = []

        for item in cart_items:
            catalog_id = item["catalog_item_id"]
            quantity = float(item["quantity"])
            
            cur.execute("SELECT price, is_available, item_name FROM RETAIL_PRODUCTS_CATALOG WHERE id = ?", (catalog_id,))
            product = cur.fetchone()
            
            if not product:
                raise ValueError(f"Item ID {catalog_id} does not exist.")
            if not product["is_available"]:
                raise ValueError(f"Sorry, {product['item_name']} is currently out of stock.")
                
            item_price = float(product["price"])
            total_cost += (item_price * quantity)
            validated_items.append((catalog_id, quantity, item_price))

        # 3. Calculate IST Timestamps & 5-Day SLA
        now_ist = datetime.now(IST)
        created_at = now_ist.strftime("%Y-%m-%d %H:%M:%S")
        delivery_date = (now_ist + timedelta(days=5)).strftime("%Y-%m-%d")

        # 4. Create the Retail Order
        cur.execute("""
            INSERT INTO RETAIL_ORDERS (user_id, created_at, delivery_date, delivery_address, total_cost, status)
            VALUES (?, ?, ?, ?, ?, 'Order Placed')
        """, (user_id, created_at, delivery_date, delivery_address, total_cost))
        
        order_id = cur.lastrowid

        # 5. Insert all Cart Items into RETAIL_ORDER_ITEMS
        for catalog_id, qty, price_at_order in validated_items:
            cur.execute("""
                INSERT INTO RETAIL_ORDER_ITEMS (retail_order_id, catalog_item_id, quantity, price_at_order)
                VALUES (?, ?, ?, ?)
            """, (order_id, catalog_id, qty, price_at_order))

        # 6. NEW: Log the Payment if the user paid online during checkout
        if payment_made and amount_paid > 0:
            cur.execute("""
                INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
                VALUES ('Retail', ?, ?, 'Gateway Payment', ?)
            """, (order_id, amount_paid, created_at))

        # Commit transaction
        conn.commit()
        
        return {
            "status": "success",
            "message": f"Order placed successfully! Expected delivery by {delivery_date}.",
            "order_id": order_id,
            "total_cost": total_cost,
            "delivery_date": delivery_date
        }
        
    except ValueError as ve:
        conn.rollback()
        return {"status": "error", "message": str(ve)}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Failed to process checkout: {str(e)}"}
    finally:
        conn.close()

def get_public_retail_catalog() -> dict:
    """
    Fetches all available retail products and groups them by category 
    for the public storefront.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # UPDATED SQL: Added image_base64
        cur.execute("""
            SELECT id, category, sku_code, item_name, description, price, unit_measure, image_base64 
            FROM RETAIL_PRODUCTS_CATALOG 
            WHERE is_available = 1 
            ORDER BY category, item_name
        """)
        rows = cur.fetchall()
        
        categorized_catalog = {}
        for row in rows:
            cat = row["category"]
            if cat not in categorized_catalog:
                categorized_catalog[cat] = []
                
            categorized_catalog[cat].append({
                "id": row["id"],
                "sku_code": row["sku_code"],
                "item_name": row["item_name"],
                "description": row["description"],
                "price": float(row["price"]),
                "unit_measure": row["unit_measure"],
                "image_base64": row["image_base64"] # NEW FIELD
            })
            
        conn.close()
        
        return {
            "status": "success",
            "data": categorized_catalog
        }
        
    except Exception as e:
        if conn:
            conn.close()
        return {
            "status": "error",
            "message": f"Could not fetch retail catalog: {str(e)}"
        }
    
def get_user_retail_orders(phone_number: str) -> dict:
    """
    Fetches all retail orders for a specific user, sorted by newest first.
    Includes an item summary and the current payment status (Paid vs Pending).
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

        # 2. Fetch all their orders WITH payment totals
        cur.execute("""
            SELECT 
                o.id, 
                o.created_at, 
                o.delivery_date, 
                o.delivery_address, 
                o.total_cost, 
                o.status,
                COALESCE(p.total_paid, 0) AS total_paid_amount
            FROM RETAIL_ORDERS o
            LEFT JOIN (
                SELECT reference_order_id, SUM(amount_paid) as total_paid
                FROM PAYMENTS
                WHERE order_type = 'Retail'
                GROUP BY reference_order_id
            ) p ON o.id = p.reference_order_id
            WHERE o.user_id = ?
            ORDER BY o.created_at DESC
        """, (user_id,))
        orders = cur.fetchall()

        order_list = []
        for order in orders:
            # 3. Fetch the item names and quantities for a quick summary
            cur.execute("""
                SELECT c.item_name, i.quantity, c.unit_measure
                FROM RETAIL_ORDER_ITEMS i
                JOIN RETAIL_PRODUCTS_CATALOG c ON i.catalog_item_id = c.id
                WHERE i.retail_order_id = ?
            """, (order["id"],))
            items = cur.fetchall()

            item_summaries = [f"{item['item_name']} ({item['quantity']}x)" for item in items]
            
            # Determine payment status
            total_cost = float(order["total_cost"])
            amount_paid = float(order["total_paid_amount"])
            payment_made = amount_paid > 0

            order_list.append({
                "order_id": order["id"],
                "created_at": order["created_at"],
                "delivery_date": order["delivery_date"],
                "delivery_address": order["delivery_address"],
                "total_cost": total_cost,
                "amount_paid": amount_paid,
                "payment_made": payment_made,
                "status": order["status"],
                "items_summary": item_summaries
            })

        return {
            "status": "success",
            "data": order_list
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Could not fetch orders: {str(e)}"}
    finally:
        conn.close()

def get_user_retail_order_details(phone_number: str, order_id: int) -> dict:
    """
    Fetches the full, itemized details of a single retail order.
    Includes security checks to ensure the user owns the order.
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

        # 2. Fetch the specific Order Header (Must match both order_id AND user_id for security!)
        cur.execute("""
            SELECT 
                o.id, 
                o.created_at, 
                o.delivery_date, 
                o.delivery_address, 
                o.total_cost, 
                o.status,
                COALESCE(p.total_paid, 0) AS total_paid_amount
            FROM RETAIL_ORDERS o
            LEFT JOIN (
                SELECT reference_order_id, SUM(amount_paid) as total_paid
                FROM PAYMENTS
                WHERE order_type = 'Retail'
                GROUP BY reference_order_id
            ) p ON o.id = p.reference_order_id
            WHERE o.id = ? AND o.user_id = ?
        """, (order_id, user_id))
        order = cur.fetchone()

        if not order:
            return {
                "status": "not_found", 
                "message": "Order not found or you do not have permission to view it."
            }

        # 3. Fetch the Itemized Order Lines
        cur.execute("""
            SELECT 
                c.sku_code,
                c.item_name, 
                c.unit_measure,
                i.quantity, 
                i.price_at_order
            FROM RETAIL_ORDER_ITEMS i
            JOIN RETAIL_PRODUCTS_CATALOG c ON i.catalog_item_id = c.id
            WHERE i.retail_order_id = ?
        """, (order_id,))
        items = cur.fetchall()

        itemized_list = []
        for item in items:
            itemized_list.append({
                "sku_code": item["sku_code"],
                "item_name": item["item_name"],
                "unit_measure": item["unit_measure"],
                "quantity": float(item["quantity"]),
                "price_at_order": float(item["price_at_order"]),
                "line_total": float(item["quantity"]) * float(item["price_at_order"])
            })

        # 4. Construct the detailed payload
        order_details = {
            "order_id": order["id"],
            "created_at": order["created_at"],
            "delivery_date": order["delivery_date"],
            "delivery_address": order["delivery_address"],
            "total_cost": float(order["total_cost"]),
            "amount_paid": float(order["total_paid_amount"]),
            "payment_made": float(order["total_paid_amount"]) > 0,
            "status": order["status"],
            "items": itemized_list
        }

        return {
            "status": "success",
            "data": order_details
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Could not fetch order details: {str(e)}"}
    finally:
        conn.close()

def cancel_user_retail_order(phone_number: str, order_id: int) -> dict:
    """
    Cancels a retail order IF it belongs to the user, is not already 
    in progress/completed, and has not been paid for.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Look up user
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        if not user:
            return {"status": "error", "message": "User not found."}
        user_id = user["id"]

        # 2. Fetch order and check ownership
        cur.execute("SELECT status FROM RETAIL_ORDERS WHERE id = ? AND user_id = ?", (order_id, user_id))
        order = cur.fetchone()

        if not order:
            return {"status": "not_found", "message": "Order not found or access denied."}

        current_status = order["status"]

        # 3. Check Status Rules
        if current_status in ["Completed", "In Progress", "Cancelled"]:
            return {
                "status": "error", 
                "message": f"Order cannot be cancelled because its status is currently '{current_status}'."
            }

        # 4. Check Payment Rules
        cur.execute("""
            SELECT SUM(amount_paid) as total_paid 
            FROM PAYMENTS 
            WHERE reference_order_id = ? AND order_type = 'Retail'
        """, (order_id,))
        payment_record = cur.fetchone()
        total_paid = float(payment_record["total_paid"] or 0.0)

        if total_paid > 0:
            return {
                "status": "error", 
                "message": "Paid orders cannot be cancelled online. Please contact the administrator to modify this order."
            }

        # 5. Pass! Execute Cancellation
        cur.execute("UPDATE RETAIL_ORDERS SET status = 'Cancelled' WHERE id = ?", (order_id,))
        conn.commit()

        return {"status": "success", "message": "Your order has been successfully cancelled."}

    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not cancel order: {str(e)}"}
    finally:
        conn.close()


def add_retail_catalog_item(
    category: str,
    sku_code: str,
    item_name: str,
    description: str,
    price: float,
    unit_measure: str,
    image_base64: str = None,
    is_available: bool = True
) -> dict:
    """
    Adds a new sweet, savoury, or combo to the retail catalog.
    Enforces SKU uniqueness.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Check if SKU already exists
        cur.execute("SELECT id FROM RETAIL_PRODUCTS_CATALOG WHERE sku_code = ?", (sku_code,))
        if cur.fetchone():
            return {
                "status": "error",
                "message": f"An item with SKU '{sku_code}' already exists."
            }
            
        # 2. Insert the new item
        cur.execute("""
            INSERT INTO RETAIL_PRODUCTS_CATALOG 
            (category, sku_code, item_name, description, price, unit_measure, image_base64, is_available)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (category, sku_code, item_name, description, price, unit_measure, image_base64, is_available))
        
        new_item_id = cur.lastrowid
        conn.commit()
        
        return {
            "status": "success",
            "message": f"Successfully added {item_name} to the catalog.",
            "item_id": new_item_id
        }
        
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not add catalog item: {str(e)}"}
    finally:
        conn.close()

def modify_retail_catalog_item(
    item_id: int,
    category: str = None,
    sku_code: str = None,
    item_name: str = None,
    description: str = None,
    price: float = None,
    unit_measure: str = None,
    image_base64: str = None,
    is_available: bool = None
) -> dict:
    """
    Performs a partial update on a retail catalog item.
    Safely checks for SKU collisions if the SKU is being modified.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # 1. Verify the item exists
        cur.execute("SELECT id FROM RETAIL_PRODUCTS_CATALOG WHERE id = ?", (item_id,))
        if not cur.fetchone():
            return {"status": "not_found", "message": f"Catalog item ID {item_id} not found."}

        # 2. If updating SKU, ensure the new SKU isn't already taken by ANOTHER item
        if sku_code is not None:
            cur.execute("SELECT id FROM RETAIL_PRODUCTS_CATALOG WHERE sku_code = ? AND id != ?", (sku_code, item_id))
            if cur.fetchone():
                return {"status": "error", "message": f"The SKU '{sku_code}' is already used by another item."}

        # 3. Dynamically build the UPDATE query
        update_clauses = []
        params = []
        
        if category is not None:
            update_clauses.append("category = ?")
            params.append(category)
        if sku_code is not None:
            update_clauses.append("sku_code = ?")
            params.append(sku_code)
        if item_name is not None:
            update_clauses.append("item_name = ?")
            params.append(item_name)
        if description is not None:
            update_clauses.append("description = ?")
            params.append(description)
        if price is not None:
            update_clauses.append("price = ?")
            params.append(price)
        if unit_measure is not None:
            update_clauses.append("unit_measure = ?")
            params.append(unit_measure)
        if image_base64 is not None:
            update_clauses.append("image_base64 = ?")
            params.append(image_base64)
        if is_available is not None:
            update_clauses.append("is_available = ?")
            params.append(is_available)
            
        # If frontend sent an empty payload
        if not update_clauses:
            return {"status": "success", "message": "No changes requested."}

        # 4. Execute Update
        params.append(item_id)
        query = f"UPDATE RETAIL_PRODUCTS_CATALOG SET {', '.join(update_clauses)} WHERE id = ?"
        
        cur.execute(query, params)
        conn.commit()
        
        return {"status": "success", "message": "Catalog item updated successfully."}
        
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not update item: {str(e)}"}
    finally:
        conn.close()

def get_all_retail_orders_admin(
    start_date: str = None, 
    end_date: str = None, 
    status_filter: str = None
) -> dict:
    """
    Fetches all retail orders for the Admin dashboard.
    Supports dynamic filtering by date range and order status.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Base query joining Orders, Users, Payments, and item names
        query = """
            SELECT
                o.id as order_id,
                o.created_at,
                o.delivery_date,
                o.total_cost,
                o.status,
                u.name as customer_name,
                u.phone_number,
                COALESCE(p.total_paid, 0) as amount_paid,
                GROUP_CONCAT(c.item_name || ' (' || CAST(CAST(i.quantity AS INTEGER) AS TEXT) || 'x)', ', ') as items_summary
            FROM RETAIL_ORDERS o
            JOIN USERS u ON o.user_id = u.id
            LEFT JOIN (
                SELECT reference_order_id, SUM(amount_paid) as total_paid
                FROM PAYMENTS
                WHERE order_type = 'Retail'
                GROUP BY reference_order_id
            ) p ON o.id = p.reference_order_id
            LEFT JOIN RETAIL_ORDER_ITEMS i ON i.retail_order_id = o.id
            LEFT JOIN RETAIL_PRODUCTS_CATALOG c ON c.id = i.catalog_item_id
            WHERE 1=1
        """
        params = []

        # Dynamically append filters if they exist
        if start_date:
            query += " AND o.created_at >= ?"
            params.append(f"{start_date} 00:00:00")

        if end_date:
            query += " AND o.created_at <= ?"
            params.append(f"{end_date} 23:59:59")

        if status_filter:
            query += " AND o.status = ?"
            params.append(status_filter)

        # Exclude archived orders
        query += " AND o.status != 'Archived'"

        # Group by order and sort newest first
        query += " GROUP BY o.id ORDER BY o.created_at DESC"

        cur.execute(query, params)
        orders = cur.fetchall()

        order_list = []
        for row in orders:
            order_list.append({
                "order_id": row["order_id"],
                "created_at": row["created_at"],
                "delivery_date": row["delivery_date"],
                "customer_name": row["customer_name"],
                "phone_number": row["phone_number"],
                "total_cost": float(row["total_cost"]),
                "amount_paid": float(row["amount_paid"]),
                "payment_made": float(row["amount_paid"]) > 0,
                "status": row["status"],
                "items_summary": row["items_summary"] or "—"
            })

        return {
            "status": "success",
            "data": order_list
        }
        
    except Exception as e:
        return {"status": "error", "message": f"Could not fetch admin orders: {str(e)}"}
    finally:
        conn.close()


def create_production_batch(
    start_date: str,
    end_date: str,
    target_delivery_date: str,
    total_batch_cost: float = 0.0
) -> dict:
    """
    Groups a date range of retail orders into a Production Batch.
    - Computes total_batch_cost from actual order totals.
    - Links each order to the batch via batch_id.
    - Aggregates item quantities across all orders for the chef's shopping list.
    - Cascades status + delivery_date to all grouped orders.
    """
    conn = get_db_connection()
    cur = conn.cursor()

    try:
        start_datetime = f"{start_date} 00:00:00"
        end_datetime   = f"{end_date} 23:59:59"

        # 1. Fetch eligible orders (not already batched, not cancelled/archived)
        cur.execute("""
            SELECT id, total_cost FROM RETAIL_ORDERS
            WHERE created_at >= ? AND created_at <= ?
            AND status IN ('Pending', 'Order Placed', 'New Order', 'Confirmed')
            AND (batch_id IS NULL)
        """, (start_datetime, end_datetime))

        eligible_orders = cur.fetchall()

        if not eligible_orders:
            return {
                "status": "error",
                "message": f"No unbatched pending orders found between {start_date} and {end_date}."
            }

        order_ids    = [o["id"] for o in eligible_orders]
        order_count  = len(order_ids)
        computed_cost = sum(o["total_cost"] or 0 for o in eligible_orders)

        placeholders = ",".join("?" * order_count)

        # 2. Aggregate items across these orders for the chef's shopping list
        cur.execute(f"""
            SELECT c.item_name, c.unit_measure, c.category,
                   SUM(roi.quantity) AS total_quantity,
                   COUNT(DISTINCT roi.retail_order_id) AS order_count
            FROM RETAIL_ORDER_ITEMS roi
            JOIN RETAIL_PRODUCTS_CATALOG c ON roi.catalog_item_id = c.id
            WHERE roi.retail_order_id IN ({placeholders})
            GROUP BY c.id
            ORDER BY c.category, c.item_name
        """, order_ids)

        chef_list_raw = cur.fetchall()

        chefs_list_dicts   = []
        shopping_list_lines = ["--- CHEF'S PRODUCTION LIST ---"]

        for row in chef_list_raw:
            chefs_list_dicts.append({
                "item_name":           row["item_name"],
                "category":            row["category"],
                "unit_measure":        row["unit_measure"],
                "total_quantity_needed": row["total_quantity"],
                "order_count":         row["order_count"],
            })
            shopping_list_lines.append(
                f"- {row['total_quantity']} × {row['unit_measure']} of {row['item_name']}"
                f"  ({row['order_count']} orders)"
            )

        aggregated_json = json.dumps(chefs_list_dicts)

        # 3. Insert the batch record — chef_shopping_list and total_batch_cost left blank for chef to fill in
        cur.execute("""
            INSERT INTO RETAIL_PRODUCTION_BATCHES
            (date_range_start, date_range_end, aggregated_items_json, chef_shopping_list,
             total_batch_cost, target_delivery_date, status)
            VALUES (?, ?, ?, '', 0, ?, 'In Preparation')
        """, (start_date, end_date, aggregated_json, target_delivery_date))

        batch_id = cur.lastrowid

        # 4. Link orders to this batch and update their status + delivery date
        cur.execute(f"""
            UPDATE RETAIL_ORDERS
            SET batch_id = ?, status = 'Processing', delivery_date = ?
            WHERE id IN ({placeholders})
        """, [batch_id, target_delivery_date] + order_ids)

        conn.commit()

        return {
            "status":            "success",
            "message":           f"Batch {batch_id} created. {order_count} orders grouped.",
            "batch_id":          batch_id,
            "target_delivery_date": target_delivery_date,
            "orders_processed":  order_count,
            "chefs_list":        chefs_list_dicts,
        }

    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not create production batch: {str(e)}"}
    finally:
        conn.close()

def get_all_production_batches(status_filter: str = None) -> dict:
    """Fetches a high-level list of all production batches, including order count per batch."""
    conn = get_db_connection()
    cur = conn.cursor()

    try:
        query = """
            SELECT b.id, b.date_range_start, b.date_range_end, b.target_delivery_date,
                   b.status, b.total_batch_cost,
                   COUNT(o.id) AS order_count,
                   COALESCE(SUM(o.total_cost), 0) AS orders_revenue
            FROM RETAIL_PRODUCTION_BATCHES b
            LEFT JOIN RETAIL_ORDERS o ON o.batch_id = b.id
            WHERE 1=1
        """
        params = []
        if status_filter:
            query += " AND b.status = ?"
            params.append(status_filter)

        query += " GROUP BY b.id ORDER BY b.id DESC"

        cur.execute(query, params)
        batches = cur.fetchall()

        return {"status": "success", "data": [dict(b) for b in batches]}
    except Exception as e:
        return {"status": "error", "message": f"Could not fetch batches: {str(e)}"}
    finally:
        conn.close()

def get_production_batch_details(batch_id: int) -> dict:
    """Fetches the batch record, parsed shopping list, and per-order summary."""
    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("SELECT * FROM RETAIL_PRODUCTION_BATCHES WHERE id = ?", (batch_id,))
        batch = cur.fetchone()

        if not batch:
            return {"status": "not_found", "message": f"Batch ID {batch_id} not found."}

        batch_dict = dict(batch)
        if batch_dict.get("aggregated_items_json"):
            batch_dict["aggregated_items_json"] = json.loads(batch_dict["aggregated_items_json"])

        # Attach per-order summary and revenue total for the detail view
        cur.execute("""
            SELECT o.id, u.name AS customer_name, u.phone_number,
                   o.delivery_address, o.total_cost, o.status
            FROM RETAIL_ORDERS o
            JOIN USERS u ON u.id = o.user_id
            WHERE o.batch_id = ?
            ORDER BY o.id
        """, (batch_id,))
        orders = [dict(r) for r in cur.fetchall()]
        batch_dict["orders"] = orders
        batch_dict["order_count"] = len(orders)
        batch_dict["orders_revenue"] = sum(o.get("total_cost") or 0 for o in orders)

        return {"status": "success", "data": batch_dict}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()

def update_batch_procurement(batch_id: int, chef_shopping_list: str, total_batch_cost: float) -> dict:
    """Saves/updates the chef's manually-entered shopping list and procurement cost for a batch."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM RETAIL_PRODUCTION_BATCHES WHERE id = ?", (batch_id,))
        if not cur.fetchone():
            return {"status": "not_found", "message": f"Batch {batch_id} not found."}
        cur.execute("""
            UPDATE RETAIL_PRODUCTION_BATCHES
            SET chef_shopping_list = ?, total_batch_cost = ?
            WHERE id = ?
        """, (chef_shopping_list, total_batch_cost, batch_id))
        conn.commit()
        return {"status": "success", "message": "Procurement details saved."}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


def update_production_batch_status(batch_id: int, new_status: str) -> dict:
    """
    Updates a batch status and bulk-updates all linked retail orders via batch_id.
    Maps batch statuses to the retail order status vocabulary.
    """
    # Batch status → retail order status mapping
    ORDER_STATUS_MAP = {
        "Planned":          "Confirmed",
        "In Preparation":   "Processing",
        "In Production":    "Processing",
        "Out for Delivery": "Sent for Delivery",
        "Delivered":        "Delivered",
    }

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("SELECT id FROM RETAIL_PRODUCTION_BATCHES WHERE id = ?", (batch_id,))
        if not cur.fetchone():
            return {"status": "not_found", "message": "Batch not found."}

        # 1. Update batch status
        cur.execute("UPDATE RETAIL_PRODUCTION_BATCHES SET status = ? WHERE id = ?", (new_status, batch_id))

        # 2. Cascade to all orders linked to this batch (skip cancelled orders)
        order_status = ORDER_STATUS_MAP.get(new_status, new_status)
        cur.execute("""
            UPDATE RETAIL_ORDERS
            SET status = ?
            WHERE batch_id = ? AND status != 'Cancelled'
        """, (order_status, batch_id))

        orders_updated = cur.rowcount
        conn.commit()

        return {
            "status":  "success",
            "message": f"Batch {batch_id} → '{new_status}'. {orders_updated} orders updated to '{order_status}'.",
            "orders_updated": orders_updated,
        }
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()

def get_user_delivery_addresses(phone_number: str) -> dict:
    """
    Fetches a unique list of past delivery addresses for a user.
    Deduplicates using SQL GROUP BY and orders by the most recently used.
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

        # 2. Fetch unique addresses, ordered by the most recent order date
        cur.execute("""
            SELECT delivery_address 
            FROM RETAIL_ORDERS 
            WHERE user_id = ? 
              AND delivery_address IS NOT NULL 
              AND TRIM(delivery_address) != ''
            GROUP BY delivery_address 
            ORDER BY MAX(id) DESC  -- FIX: Changed from MAX(created_at) to MAX(id)
        """, (user_id,))
        
        rows = cur.fetchall()
        
        # 3. Extract just the strings into a flat list for the frontend
        addresses = [row["delivery_address"] for row in rows]
        
        return {"status": "success", "data": addresses}
        
    except Exception as e:
        return {"status": "error", "message": f"Could not fetch addresses: {str(e)}"}
    finally:
        conn.close()


def get_all_retail_catalog_admin() -> dict:
    """
    Returns ALL catalog items (including unavailable) for admin management.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, category, sku_code, item_name, description, price, unit_measure, is_available, image_base64
            FROM RETAIL_PRODUCTS_CATALOG
            ORDER BY category, item_name
        """)
        rows = cur.fetchall()
        items = [{
            "id":           row["id"],
            "category":     row["category"],
            "sku_code":     row["sku_code"],
            "item_name":    row["item_name"],
            "description":  row["description"] or "",
            "price":        float(row["price"]),
            "unit_measure": row["unit_measure"],
            "is_available": bool(row["is_available"]),
            "image_base64": row["image_base64"],
        } for row in rows]
        return {"status": "success", "data": items}
    except Exception as e:
        return {"status": "error", "message": f"Could not fetch catalog: {str(e)}"}
    finally:
        conn.close()


def log_retail_payment(phone_number: str, order_id: int, amount_paid: float, payment_type: str = "Gateway Payment") -> dict:
    """
    Logs a payment entry for a retail order.
    Used for testing/manual payments until a real gateway is connected.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        if not user:
            return {"status": "error", "message": "User not found."}
        user_id = user["id"]

        cur.execute("SELECT id, total_cost FROM RETAIL_ORDERS WHERE id = ? AND user_id = ?", (order_id, user_id))
        order = cur.fetchone()
        if not order:
            return {"status": "error", "message": "Order not found or access denied."}

        now_ist = datetime.now(IST)
        cur.execute("""
            INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
            VALUES ('Retail', ?, ?, ?, ?)
        """, (order_id, amount_paid, payment_type, now_ist.strftime("%Y-%m-%d %H:%M:%S")))

        conn.commit()
        return {"status": "success", "message": "Payment logged successfully.", "amount_paid": amount_paid}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not log payment: {str(e)}"}
    finally:
        conn.close()


def archive_retail_order(order_id: int) -> dict:
    """Soft-deletes a retail order by setting its status to 'Archived'."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM RETAIL_ORDERS WHERE id = ?", (order_id,))
        if not cur.fetchone():
            return {"status": "not_found", "message": f"Retail order {order_id} not found."}
        cur.execute("UPDATE RETAIL_ORDERS SET status = 'Archived' WHERE id = ?", (order_id,))
        conn.commit()
        return {"status": "success", "message": f"Retail order {order_id} archived."}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


def get_archived_retail_orders() -> dict:
    """Fetches all archived retail orders for the admin Archive tab."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT
                o.id as order_id, o.created_at, o.delivery_date, o.total_cost, o.status,
                u.name as customer_name, u.phone_number,
                COALESCE(p.total_paid, 0) as amount_paid,
                GROUP_CONCAT(c.item_name || ' (' || CAST(CAST(i.quantity AS INTEGER) AS TEXT) || 'x)', ', ') as items_summary
            FROM RETAIL_ORDERS o
            JOIN USERS u ON o.user_id = u.id
            LEFT JOIN (
                SELECT reference_order_id, SUM(amount_paid) as total_paid
                FROM PAYMENTS WHERE order_type = 'Retail' GROUP BY reference_order_id
            ) p ON o.id = p.reference_order_id
            LEFT JOIN RETAIL_ORDER_ITEMS i ON i.retail_order_id = o.id
            LEFT JOIN RETAIL_PRODUCTS_CATALOG c ON c.id = i.catalog_item_id
            WHERE o.status = 'Archived'
            GROUP BY o.id ORDER BY o.created_at DESC
        """)
        rows = cur.fetchall()
        return {"status": "success", "data": [{
            "order_id": r["order_id"], "created_at": r["created_at"],
            "delivery_date": r["delivery_date"], "customer_name": r["customer_name"],
            "phone_number": r["phone_number"], "total_cost": float(r["total_cost"]),
            "amount_paid": float(r["amount_paid"]),
            "payment_made": float(r["amount_paid"]) > 0,
            "status": r["status"], "items_summary": r["items_summary"] or "—",
        } for r in rows]}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


def get_retail_order_details_admin(order_id: int) -> dict:
    """Admin-only: fetches full itemized details of a retail order for invoice generation."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT o.id, o.created_at, o.delivery_date, o.delivery_address, o.total_cost, o.status,
                   u.name as customer_name, u.phone_number,
                   COALESCE(p.total_paid, 0) AS amount_paid
            FROM RETAIL_ORDERS o
            JOIN USERS u ON o.user_id = u.id
            LEFT JOIN (
                SELECT reference_order_id, SUM(amount_paid) as total_paid
                FROM PAYMENTS WHERE order_type = 'Retail' GROUP BY reference_order_id
            ) p ON o.id = p.reference_order_id
            WHERE o.id = ?
        """, (order_id,))
        order = cur.fetchone()
        if not order:
            return {"status": "not_found", "message": f"Retail order {order_id} not found."}

        cur.execute("""
            SELECT c.sku_code, c.item_name, c.unit_measure, i.quantity, i.price_at_order
            FROM RETAIL_ORDER_ITEMS i
            JOIN RETAIL_PRODUCTS_CATALOG c ON i.catalog_item_id = c.id
            WHERE i.retail_order_id = ?
        """, (order_id,))
        items = [{
            "sku_code": r["sku_code"], "item_name": r["item_name"],
            "unit_measure": r["unit_measure"], "quantity": float(r["quantity"]),
            "price_at_order": float(r["price_at_order"]),
            "line_total": float(r["quantity"]) * float(r["price_at_order"]),
        } for r in cur.fetchall()]

        return {"status": "success", "data": {
            "order_id": order["id"], "created_at": order["created_at"],
            "delivery_date": order["delivery_date"], "delivery_address": order["delivery_address"],
            "customer_name": order["customer_name"], "phone_number": order["phone_number"],
            "total_cost": float(order["total_cost"]),
            "amount_paid": float(order["amount_paid"]),
            "payment_made": float(order["amount_paid"]) > 0,
            "status": order["status"], "items": items,
        }}
    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


def create_retail_order_admin(
    name: str,
    phone_number: str,
    delivery_address: str,
    cart_items: list,
    payment_made: bool = False,
    amount_paid: float = 0.0,
    delivery_date: str = None,
) -> dict:
    """
    Admin walk-in: auto-registers customer if needed, then creates a retail order
    on their behalf. No 5-day SLA enforced — delivery_date is admin-specified or today.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # 1. Find or create user
        cur.execute("SELECT id FROM USERS WHERE phone_number = ?", (phone_number,))
        user = cur.fetchone()
        if user:
            user_id = user["id"]
        else:
            from security import get_password_hash
            safe_name = name.replace(" ", "").lower()
            raw_pw = safe_name[:4].ljust(4, 'a') + phone_number[-4:]
            cur.execute(
                "INSERT INTO USERS (name, phone_number, password_hash, role) VALUES (?, ?, ?, 'Visitor')",
                (name, phone_number, get_password_hash(raw_pw))
            )
            user_id = cur.lastrowid

        if not cart_items:
            return {"status": "error", "message": "Cart is empty."}

        # 2. Validate and price items
        total_cost = 0.0
        validated = []
        for item in cart_items:
            cur.execute(
                "SELECT price, is_available, item_name FROM RETAIL_PRODUCTS_CATALOG WHERE id = ?",
                (item["catalog_item_id"],)
            )
            product = cur.fetchone()
            if not product:
                raise ValueError(f"Item ID {item['catalog_item_id']} not found.")
            if not product["is_available"]:
                raise ValueError(f"{product['item_name']} is out of stock.")
            qty = float(item["quantity"])
            price = float(product["price"])
            total_cost += qty * price
            validated.append((item["catalog_item_id"], qty, price))

        # 3. Create order
        now_ist = datetime.now(IST)
        created_at = now_ist.strftime("%Y-%m-%d %H:%M:%S")
        del_date = delivery_date or now_ist.strftime("%Y-%m-%d")

        cur.execute("""
            INSERT INTO RETAIL_ORDERS (user_id, created_at, delivery_date, delivery_address, total_cost, status)
            VALUES (?, ?, ?, ?, ?, 'Order Placed')
        """, (user_id, created_at, del_date, delivery_address, total_cost))
        order_id = cur.lastrowid

        for catalog_id, qty, price_at_order in validated:
            cur.execute("""
                INSERT INTO RETAIL_ORDER_ITEMS (retail_order_id, catalog_item_id, quantity, price_at_order)
                VALUES (?, ?, ?, ?)
            """, (order_id, catalog_id, qty, price_at_order))

        if payment_made and amount_paid > 0:
            cur.execute("""
                INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
                VALUES ('Retail', ?, ?, 'Cash', ?)
            """, (order_id, amount_paid, created_at))

        conn.commit()
        return {"status": "success", "message": "Walk-in order created.", "order_id": order_id, "total_cost": total_cost}

    except ValueError as ve:
        conn.rollback()
        return {"status": "error", "message": str(ve)}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Failed: {str(e)}"}
    finally:
        conn.close()


def update_retail_order_status(order_id: int, new_status: str) -> dict:
    """Admin: updates the status of a retail order."""
    allowed = {"New Order", "Confirmed", "Processing", "Sent for Delivery", "Delivered", "Cancelled"}
    if new_status not in allowed:
        return {"status": "error", "message": f"Invalid status '{new_status}'."}
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM RETAIL_ORDERS WHERE id = ?", (order_id,))
        if not cur.fetchone():
            return {"status": "not_found", "message": f"Retail order {order_id} not found."}
        cur.execute("UPDATE RETAIL_ORDERS SET status = ? WHERE id = ?", (new_status, order_id))
        conn.commit()
        return {"status": "success", "message": f"Order {order_id} status updated to '{new_status}'."}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": str(e)}
    finally:
        conn.close()


def log_retail_payment_admin(order_id: int, amount_paid: float, payment_type: str = "Cash") -> dict:
    """Admin-only: logs a payment for any retail order without ownership check."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id FROM RETAIL_ORDERS WHERE id = ?", (order_id,))
        if not cur.fetchone():
            return {"status": "not_found", "message": "Retail order not found."}

        now_ist = datetime.now(IST)
        cur.execute("""
            INSERT INTO PAYMENTS (order_type, reference_order_id, amount_paid, payment_type, payment_date)
            VALUES ('Retail', ?, ?, ?, ?)
        """, (order_id, amount_paid, payment_type, now_ist.strftime("%Y-%m-%d %H:%M:%S")))

        conn.commit()
        return {"status": "success", "message": "Payment logged.", "amount_paid": amount_paid}
    except Exception as e:
        conn.rollback()
        return {"status": "error", "message": f"Could not log payment: {str(e)}"}
    finally:
        conn.close()