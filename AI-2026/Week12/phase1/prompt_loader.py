"""Load persona instructions from the editable Markdown prompt catalog."""

from functools import lru_cache
from pathlib import Path

from schemas import Persona


PROMPTS_FILE = Path(__file__).with_name("prompts.md")


@lru_cache(maxsize=1)
def load_persona_prompts(path: Path = PROMPTS_FILE) -> dict[Persona, str]:
    """Parse level-two persona sections and validate that all personas exist."""
    sections: dict[str, list[str]] = {}
    active_section: str | None = None

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            active_section = line[3:].strip()
            sections[active_section] = []
        elif active_section is not None:
            sections[active_section].append(line)

    prompts: dict[Persona, str] = {}
    for persona in Persona:
        content = "\n".join(sections.get(persona.value, [])).strip()
        if not content:
            raise ValueError(f"Missing prompt section for persona: {persona.value}")
        for required_heading in ("### Goal", "### Actions and Instructions", "### Evaluation"):
            if required_heading not in content:
                raise ValueError(
                    f"{persona.value} prompt must include {required_heading}"
                )
        prompts[persona] = content

    return prompts


def get_persona_prompt(persona: Persona) -> str:
    return load_persona_prompts()[persona]

