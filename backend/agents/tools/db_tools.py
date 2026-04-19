# agents/tools/db_tools.py

from typing import List, Dict, Any
import sqlite3
import re
from database import get_db_connection


FORBIDDEN_KEYWORDS = [
    "insert", "update", "delete", "drop",
    "alter", "truncate", "create", "replace"
]


def validate_query(query: str) -> None:
    """
    Ensures only safe read-only SQL queries are executed.
    """

    if not query or not query.strip():
        raise ValueError("Query cannot be empty.")

    cleaned = query.strip()

    # Block multiple statements (basic injection protection)
    if ";" in cleaned.rstrip(";"):
        raise ValueError("Multiple SQL statements are not allowed.")

    # Must be SELECT
    if not re.match(r"^\s*select\b", cleaned, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")

    # Block forbidden operations using word boundaries
    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", cleaned, re.IGNORECASE):
            raise ValueError(f"Forbidden keyword detected: {keyword}")


def execute_read_query(query: str) -> List[Dict[str, Any]]:
    """
    Execute a validated SQL SELECT query and return rows.
    """

    validate_query(query)

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute(query)
        rows = cur.fetchall()

        # Convert to list of dicts
        result = [dict(row) for row in rows]

        return result

    finally:
        conn.close()


def run_safe_query(query: str) -> Dict[str, Any]:
    """
    Safe wrapper for executing queries.

    Returns structured response for agent consumption.
    """

    try:
        data = execute_read_query(query)

        return {
            "status": "success",
            "data": data,
            "row_count": len(data)
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }