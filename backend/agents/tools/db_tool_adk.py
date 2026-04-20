# agents/tools/db_tool_adk.py

from typing import Dict, Any, List
from agents.tools.db_tools import run_safe_query


def execute_sql_query(query: str) -> Dict[str, Any]:
    """
    Execute a READ-ONLY SQL query on the system database.

    Rules:
    - Only SELECT queries are allowed
    - No INSERT, UPDATE, DELETE, DROP, ALTER
    - Query must be valid SQL

    Args:
        query (str): SQL SELECT query

    Returns:
        dict:
            {
                "status": "success" | "error",
                "data": list[dict],   # rows
                "message": str        # error if any
            }

    Use this tool whenever:
    - You need real data from database
    - You generated a SQL query
    """

    print("Running this Query: ", query)
    result = run_safe_query(query)

    return result