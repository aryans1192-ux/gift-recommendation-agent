"""Profile analyzer node.

Produces a tight human-readable summary of the contact that downstream
nodes can use as context.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.services.groq_service import groq_service
from app.utils.logger import get_logger

log = get_logger(__name__)

PROMPT_PATH = Path("app/prompts/profile_analysis.txt")


def profile_analyzer(state):
    contact = state.get("contact") or {}
    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = template.replace("{profile}", json.dumps(contact, indent=2))

    log.info("profile_analyzer: summarising contact")
    summary = groq_service.invoke(prompt).strip()
    return {"profile_summary": summary}
