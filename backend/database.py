import sqlite3

def get_db_connection():
    """Establishes and returns a connection to the SQLite database."""
    conn = sqlite3.connect("sri_caterers.db")
    conn.row_factory = sqlite3.Row  # Allows us to access columns by name
    return conn

def run_migrations():
    """Applies incremental schema migrations that are safe to run on every startup."""
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        # Add image_base64 to CATERING_MENU_CATALOG if not already present
        cur.execute("PRAGMA table_info(CATERING_MENU_CATALOG)")
        cols = [row["name"] for row in cur.fetchall()]
        if "image_base64" not in cols:
            cur.execute("ALTER TABLE CATERING_MENU_CATALOG ADD COLUMN image_base64 TEXT")
        conn.commit()
    finally:
        conn.close()