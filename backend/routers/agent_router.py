# agent_router.py

from fastapi import APIRouter
from pydantic import BaseModel

from agents.runner.adk_runner import run_agent


router = APIRouter(
    prefix="/api/admin/agent",
    tags=["Admin Agent"]
)


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


@router.post("/chat")
async def chat(request: ChatRequest):
    result = await run_agent(
        message=request.message,
        session_id=request.session_id
    )

    return result