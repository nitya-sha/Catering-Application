# agents/orchestrator/admin_agent.py

import os
from datetime import datetime, timezone, timedelta
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import Agent

load_dotenv()  # ensure GOOGLE_API_KEY and LLM_MODEL are in env before ADK initializes

from agents.tools.db_tool_adk import execute_sql_query


# -------------------------
# Skill instruction loader
# -------------------------

def _load_skill_instructions(skill_dir: Path) -> str:
    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    parts = skill_md.split("---", 2)
    instructions = parts[2].strip() if len(parts) >= 3 else skill_md

    references_dir = skill_dir / "references"
    if references_dir.exists():
        for f in sorted(references_dir.iterdir()):
            if f.is_file():
                instructions += f"\n\n## Reference: {f.name}\n{f.read_text(encoding='utf-8')}"

    return instructions


_BASE = Path("agents/skills")
_DB_INSTRUCTIONS       = _load_skill_instructions(_BASE / "db_skill_toolset/db-insight")
_FOLLOWUP_INSTRUCTIONS = _load_skill_instructions(_BASE / "followup-questioning")

_IST = timezone(timedelta(hours=5, minutes=30))


def _build_system_prompt() -> str:
    now_ist      = datetime.now(_IST)
    today_str    = now_ist.strftime("%Y-%m-%d")
    tomorrow_str = (now_ist + timedelta(days=1)).strftime("%Y-%m-%d")
    day_name     = now_ist.strftime("%A, %d %B %Y")

    return f"""
You are an Admin Orchestrator Agent for Sri Caterers.

## Current Date & Time (IST)
- Today      : {today_str} ({day_name})
- Tomorrow   : {tomorrow_str}
- Use these values whenever the user refers to "today", "tomorrow", "this week", etc.

Responsibilities:
- Understand admin requests about orders, customers, and business data
- Use the execute_sql_query tool for all database lookups
- Never hallucinate database values — always query for real data
- Always include exactly one follow-up question at the end of every response

---

{_DB_INSTRUCTIONS}

---

{_FOLLOWUP_INSTRUCTIONS}
"""


# -------------------------
# Agent builder
# -------------------------

FALLBACK_MODELS = [
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-3.1-flash-lite-preview",
    "gemini-3-flash-preview",
]


def build_admin_agent(model: str = FALLBACK_MODELS[0]) -> Agent:
    return Agent(
        name="admin_orchestrator",
        model=model,
        instruction=_build_system_prompt(),
        tools=[execute_sql_query],
    )
