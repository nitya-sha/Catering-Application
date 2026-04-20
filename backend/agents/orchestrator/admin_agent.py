# agents/orchestrator/admin_agent.py

import os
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


# -------------------------
# System prompt
# -------------------------

SYSTEM_PROMPT = f"""
You are an Admin Orchestrator Agent for Sri Caterers.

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

def build_admin_agent():
    model = os.getenv("LLM_MODEL", "gemini-2.0-flash").strip()
    return Agent(
        name="admin_orchestrator",
        model=model,
        instruction=SYSTEM_PROMPT,
        tools=[execute_sql_query],
    )
