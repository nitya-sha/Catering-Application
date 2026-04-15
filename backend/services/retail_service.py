from database import get_db_connection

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