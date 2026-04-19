# agents/skills/followup_questioning_toolset.py

from pathlib import Path
from google.adk.tools import skill_toolset
from google.adk.skills import models


def load_followup_questioning_skill():
    skill_dir = Path("agents/skills/followup-questioning")

    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")

    # Split frontmatter and body
    parts = skill_md.split("---", 2)
    instructions = parts[2].strip()

    # Load optional references (if any later)
    references_dir = skill_dir / "references"
    references = {}

    if references_dir.exists():
        references = {
            f.name: f.read_text(encoding="utf-8")
            for f in references_dir.iterdir()
            if f.is_file()
        }

    followup_skill = models.Skill(
        frontmatter=models.Frontmatter(
            name="followup-questioning",
            description="Generate a single relevant follow-up question to guide the user or clarify intent",
            metadata={
                "domain": "conversation",
                "type": "interaction"
            }
        ),
        instructions=instructions,
        resources=models.Resources(references=references)
    )

    return followup_skill