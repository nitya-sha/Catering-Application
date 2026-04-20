from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class Frontmatter:
    name: str
    description: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Resources:
    references: Dict[str, str] = field(default_factory=dict)


@dataclass
class Skill:
    frontmatter: Frontmatter
    instructions: str
    resources: Resources = field(default_factory=Resources)
