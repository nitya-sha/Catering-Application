# agents/session/event_adapter.py

from typing import List, Dict, Any
from datetime import datetime


def _build_event(role: str, content: str) -> Dict[str, Any]:
    """
    Standardized event format compatible with ADK-style pipelines.
    """

    return {
        "type": "message",
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat()
    }


def convert_chat_history_to_events(chat_history: List[Dict]) -> List[Dict]:
    """
    Converts frontend chat history into structured event format.

    Input:
    [
        {"role": "user", "message": "Hi"},
        {"role": "assistant", "message": "Hello"}
    ]

    Output:
    [
        {
            "type": "message",
            "role": "user",
            "content": "Hi",
            "timestamp": "..."
        }
    ]
    """

    events: List[Dict[str, Any]] = []

    for item in chat_history:
        role = item.get("role")
        message = item.get("message")

        if not role or not message:
            continue

        events.append(_build_event(role, message))

    return events


def build_user_event(message: str) -> Dict[str, Any]:
    return _build_event("user", message)


def build_assistant_event(message: str) -> Dict[str, Any]:
    return _build_event("assistant", message)