from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.orchestrator.admin_agent import build_admin_agent


# -------------------------
# Init (singleton)
# -------------------------

session_service = InMemorySessionService()
agent = build_admin_agent()

runner = Runner(
    agent=agent,
    app_name="admin_app",
    session_service=session_service
)


# -------------------------
# Helper: convert history → ADK messages
# -------------------------

def _convert_chat_history(chat_history):
    """
    Convert frontend chat history → ADK Content format
    """
    messages = []

    for item in chat_history:
        role = item.get("role")
        content = item.get("message")

        if not role or not content:
            continue

        messages.append(
            types.Content(
                role=role,
                parts=[types.Part(text=content)]
            )
        )

    return messages


def _extract_text_from_event(event) -> str | None:
    content = getattr(event, "content", None)
    if content is None:
        return None

    parts = getattr(content, "parts", None) or []
    text_parts = [
        part.text for part in parts
        if getattr(part, "text", None)
    ]

    if not text_parts:
        return None

    return "\n".join(text_parts).strip()


# -------------------------
# Main runner
# -------------------------

# async def run_agent(
#     message: str,
#     chat_history=None,
#     user_id="default_user",
#     session_id=None
# ):
#     """
#     ADK-compliant execution flow
#     """

#     # -------------------------
#     # Step 1: Create session if needed
#     # -------------------------

#     if not session_id:
#         session = await session_service.create_session(
#             app_name="admin_app",
#             user_id=user_id
#         )
#         session_id = session.id

#         # Bootstrap chat history ONLY ONCE
#         if chat_history:
#             history_messages = _convert_chat_history(chat_history)

#             for msg in history_messages:
#                 session.events.append({
#                     "content": msg
#                 })

#     # -------------------------
#     # Step 2: Run agent
#     # -------------------------

#     user_message = types.Content(
#         role="user",
#         parts=[types.Part(text=message)]
#     )

#     final_response = None

#     async for event in runner.run_async(
#         user_id=user_id,
#         session_id=session_id,
#         new_message=user_message
#     ):
#         if not event.is_final_response():
#             continue

#         text = _extract_text_from_event(event)
#         if text:
#             final_response = text

#     if final_response is None:
#         final_response = "No textual response was produced by the agent."

#     return {
#         "response": final_response,
#         "session_id": session_id
#     }


async def run_agent(
    message: str,
    user_id="default_user",
    session_id=None
):

    if not session_id:
        session = await session_service.create_session(
            app_name="admin_app",
            user_id=user_id
        )
        session_id = session.id

    user_message = types.Content(
        role="user",
        parts=[types.Part(text=message)]
    )

    final_response = None

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=user_message
    ):
        if not event.is_final_response():
            continue

        text = _extract_text_from_event(event)
        if text:
            final_response = text

    return {
        "response": final_response,
        "session_id": session_id
    }