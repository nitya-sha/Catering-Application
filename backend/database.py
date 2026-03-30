import sqlite3

def get_db_connection():
    """Establishes and returns a connection to the SQLite database."""
    conn = sqlite3.connect("sri_caterers.db")
    conn.row_factory = sqlite3.Row  # Allows us to access columns by name
    return conn