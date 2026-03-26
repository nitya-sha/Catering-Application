import sqlite3

def init_db():
    # Connect to the SQLite database (this will create it if it doesn't exist)
    conn = sqlite3.connect("sri_caterers.db")
    
    # Enable foreign key constraints (SQLite has them off by default)
    conn.execute("PRAGMA foreign_keys = ON;")
    
    cur = conn.cursor()

    # 1. USER & ACCESS MANAGEMENT
    cur.execute("""
    CREATE TABLE IF NOT EXISTS USERS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone_number TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL,
        password_hash TEXT,
        is_verified BOOLEAN DEFAULT 0
    )
    """)

    # 2. MASTER CATALOGS & FUNCTIONS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_PRODUCTS_CATALOG (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sku_code TEXT UNIQUE NOT NULL,
        item_name TEXT NOT NULL,
        price REAL NOT NULL,
        unit_measure TEXT NOT NULL,
        is_available BOOLEAN DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS CATERING_MENU_CATALOG (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT NOT NULL,
        course_category TEXT NOT NULL,
        price REAL NOT NULL,
        is_available BOOLEAN DEFAULT 1
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS CATERING_FUNCTIONS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        function_name TEXT UNIQUE NOT NULL
    )
    """)

    # 3. MAPPING TABLE (Many-to-Many)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS FUNCTION_MENU_MAPPING (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        function_id INTEGER NOT NULL,
        menu_item_id INTEGER NOT NULL,
        is_default_selection BOOLEAN DEFAULT 0,
        FOREIGN KEY (function_id) REFERENCES CATERING_FUNCTIONS(id) ON DELETE CASCADE,
        FOREIGN KEY (menu_item_id) REFERENCES CATERING_MENU_CATALOG(id) ON DELETE CASCADE
    )
    """)

    # 4. CATERING LIFECYCLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS SALES_LEADS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        function_id INTEGER NOT NULL,
        event_details TEXT,
        status TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES USERS(id),
        FOREIGN KEY (function_id) REFERENCES CATERING_FUNCTIONS(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS CATERING_ORDERS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lead_id INTEGER NOT NULL UNIQUE,
        total_bill_amount REAL,
        is_frozen BOOLEAN DEFAULT 0,
        FOREIGN KEY (lead_id) REFERENCES SALES_LEADS(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS MENU_VERSIONS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        version_number INTEGER NOT NULL,
        menu_json TEXT NOT NULL,
        saved_at TEXT NOT NULL,
        FOREIGN KEY (order_id) REFERENCES CATERING_ORDERS(id) ON DELETE CASCADE
    )
    """)

    # 5. PROCUREMENT & BATCHES
    cur.execute("""
    CREATE TABLE IF NOT EXISTS ORDER_PROCUREMENT (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL UNIQUE,
        shopping_list_text TEXT,
        total_material_cost REAL,
        FOREIGN KEY (order_id) REFERENCES CATERING_ORDERS(id) ON DELETE CASCADE
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_PRODUCTION_BATCHES (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date_range_start TEXT NOT NULL,
        date_range_end TEXT NOT NULL,
        aggregated_items_json TEXT,
        chef_shopping_list TEXT,
        total_batch_cost REAL,
        status TEXT NOT NULL
    )
    """)

    # 6. RETAIL OPERATIONS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_ORDERS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        batch_id INTEGER,
        delivery_date TEXT NOT NULL,
        delivery_address TEXT,
        total_cost REAL,
        status TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES USERS(id),
        FOREIGN KEY (batch_id) REFERENCES RETAIL_PRODUCTION_BATCHES(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS RETAIL_ORDER_ITEMS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        retail_order_id INTEGER NOT NULL,
        catalog_item_id INTEGER NOT NULL,
        quantity REAL NOT NULL,
        price_at_order REAL NOT NULL,
        FOREIGN KEY (retail_order_id) REFERENCES RETAIL_ORDERS(id) ON DELETE CASCADE,
        FOREIGN KEY (catalog_item_id) REFERENCES RETAIL_PRODUCTS_CATALOG(id)
    )
    """)

    # 7. FINANCIAL LEDGER
    cur.execute("""
    CREATE TABLE IF NOT EXISTS PAYMENTS (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_type TEXT NOT NULL,
        reference_order_id INTEGER NOT NULL,
        amount_paid REAL NOT NULL,
        payment_type TEXT NOT NULL,
        payment_date TEXT NOT NULL
    )
    """)

    # Commit the changes and close the connection
    conn.commit()
    conn.close()
    print("Database schema initialized successfully.")

if __name__ == "__main__":
    init_db()