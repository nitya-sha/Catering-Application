import logging

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google.genai.errors import ServerError, ClientError

from agents.orchestrator.admin_agent import build_admin_agent, FALLBACK_MODELS

logger = logging.getLogger(__name__)

session_service = InMemorySessionService()


def _build_runner(model: str) -> Runner:
    return Runner(
        agent=build_admin_agent(model),
        app_name="admin_app",
        session_service=session_service,
    )


def _convert_chat_history(chat_history):
    messages = []
    for item in chat_history:
        role = item.get("role")
        content = item.get("message")
        if not role or not content:
            continue
        messages.append(
            types.Content(role=role, parts=[types.Part(text=content)])
        )
    return messages


async def run_agent(
    message: str,
    chat_history=None,
    user_id="default_user",
    session_id=None,
):
    # Create session once (shared across model retries)
    if not session_id:
        session = await session_service.create_session(
            app_name="admin_app",
            user_id=user_id,
        )
        session_id = session.id

        if chat_history:
            for msg in _convert_chat_history(chat_history):
                session.events.append({"content": msg})

    user_message = types.Content(
        role="user",
        parts=[types.Part(text=message)],
    )

    last_error = None

    for model in FALLBACK_MODELS:
        try:
            runner = _build_runner(model)
            final_response = None

            async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=user_message,
            ):
                if event.is_final_response():
                    final_response = event.content.parts[0].text

            if model != FALLBACK_MODELS[0]:
                logger.info("Used fallback model: %s", model)

            return {"response": final_response, "session_id": session_id}

        except ServerError as e:
            if e.code == 503:
                logger.warning("Model %s unavailable (503), trying next fallback", model)
                last_error = e
                continue
            raise
        except ClientError as e:
            if e.code == 429:
                logger.warning("Model %s rate-limited (429), trying next fallback", model)
                last_error = e
                continue
            raise

    raise last_error
