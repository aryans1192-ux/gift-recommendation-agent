"""Guardrail filter node.

Removes signals that are sensitive (religion, politics, health, etc.) so the
downstream workflow can never use them to personalise a gift.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.services.groq_service import groq_service
from app.utils.helpers import extract_json
from app.utils.logger import get_logger

log = get_logger(__name__)

PROMPT_PATH = Path("app/prompts/guardrail_filter.txt")


def guardrail_filter(state):
    strong = list(state.get("strong_signals") or [])
    weak = list(state.get("weak_signals") or [])
    signals = strong + weak

    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = template.replace(
        "{signals}", json.dumps(signals, indent=2, ensure_ascii=False)
    )

    log.info("guardrail_filter: reviewing %d signals", len(signals))
    response = groq_service.invoke(prompt)

    try:
        result = extract_json(response)
    except Exception as exc:
        log.error("guardrail_filter: failed to parse JSON (%s)", exc)
        return {"safe_signals": signals, "removed_signals": []}

    return {
        "safe_signals": list(result.get("safe_signals", []) or []),
        "removed_signals": list(result.get("removed_signals", []) or []),
    }
