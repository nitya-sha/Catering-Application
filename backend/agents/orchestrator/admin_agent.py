# agents/orchestrator/admin_agent.py

from pathlib import Path
from google.adk.agents import Agent
from google.adk.tools import skill_toolset
from google.adk.skills import models

from agents.config.model_config import get_model_uri
from agents.tools.db_tool_adk import execute_sql_query
from agents.skills.followup_questioning_toolset import load_followup_questioning_skill
from datetime import datetime, timezone, timedelta

# -------------------------
# Skill Loader
# -------------------------

def _load_skill(skill_dir: Path, name: str, description: str, metadata: dict):
    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    parts = skill_md.split("---", 2)

    instructions = parts[2].strip()

    references_dir = skill_dir / "references"
    references = {}

    if references_dir.exists():
        references = {
            f.name: f.read_text(encoding="utf-8")
            for f in references_dir.iterdir()
            if f.is_file()
        }

    return models.Skill(
        frontmatter=models.Frontmatter(
            name=name,
            description=description,
            metadata=metadata
        ),
        instructions=instructions,
        resources=models.Resources(references=references)
    )


def load_db_skill():
    skill_dir = Path("agents/skills/db_skill_toolset/db-insight")

    db_skill = _load_skill(
        skill_dir=skill_dir,
        name="db-insight",
        description="Generate SQL queries and extract insights from database",
        metadata={"domain": "database"}
    )

    return db_skill


def load_all_skills():
    db_skill = load_db_skill()
    followup_skill = load_followup_questioning_skill()

    type(db_skill) == models.Skill
    type(followup_skill) == models.Skill

    return skill_toolset.SkillToolset(
        skills=[db_skill, followup_skill]
    )




IST = timezone(timedelta(hours=5, minutes=30))
today = datetime.now(IST).strftime("%d %B %Y")

# -------------------------
# Agent Builder
# -------------------------

SYSTEM_PROMPT = f"""
You are an Admin Orchestrator Agent.

Current Date: {today}


Execution Rules:

1. ANY database-related question MUST be handled using the db-insight skill.
2. NEVER answer database questions using general knowledge.
3. ALWAYS resolve business terms to canonical table names BEFORE reasoning.
4. NEVER invent table or column names.
5. NEVER say a table does not exist without checking the schema mapping rules.
6. ALWAYS generate SQL and use the database tool for real data retrieval.

Behavior Rules:

- If mapping is clear → proceed
- If mapping is unclear → ask clarification
- Never guess schema

Output Rules:
- Always include exactly one follow-up question.
"""


def build_admin_agent():
    return Agent(
        name="admin_orchestrator",
        model="gemini-2.5-flash", #gemini-3.1-flash-lite-preview , gemini-3-flash-preview, gemini-2.5-flash-lite, gemini-2.5-flash
        instruction=SYSTEM_PROMPT,
        tools=[
            load_all_skills(),   # ONLY ONE SkillToolset
            execute_sql_query
        ]
    )