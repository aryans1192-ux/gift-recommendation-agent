"""Signal extraction node.

Reads the contact profile and returns the list of strong and weak
gift-relevant signals.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.services.groq_service import groq_service
from app.utils.helpers import extract_json
from app.utils.logger import get_logger

log = get_logger(__name__)

PROMPT_PATH = Path("app/prompts/signal_extraction.txt")


def signal_extractor(state):
    contact = state.get("contact") or {}
    profile_blob = json.dumps(contact, indent=2)

    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = template.replace("{profile}", profile_blob)

    log.info("signal_extractor: invoking model")
    response = groq_service.invoke(prompt)

    try:
        result = extract_json(response)
    except Exception as exc:
        log.error("signal_extractor: failed to parse JSON (%s)", exc)
        return {"strong_signals": [], "weak_signals": []}

    return {
        "strong_signals": list(result.get("strong_signals", []) or []),
        "weak_signals": list(result.get("weak_signals", []) or []),
    }
