"""Critic agent node.

Reviews the final bundle, surfaces issues, and decides whether the workflow
should regenerate signals, queries, or just hand the bundle to a human
reviewer.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.services.groq_service import groq_service
from app.utils.helpers import extract_json
from app.utils.logger import get_logger

log = get_logger(__name__)

PROMPT_PATH = Path("app/prompts/critic.txt")


def critic_agent(state):
    contact = state.get("contact") or {}
    safe_signals = list(state.get("safe_signals") or [])
    recommendations = list(state.get("ranked_products") or [])

    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = (
        template.replace("{profile}", json.dumps(contact, indent=2))
        .replace("{context}", json.dumps(contact.get("gift_context", {}), indent=2))
        .replace("{signals}", json.dumps(safe_signals, indent=2))
        .replace("{recommendations}", json.dumps(recommendations, indent=2))
    )

    log.info("critic_agent: reviewing bundle")
    response = groq_service.invoke(prompt)
    try:
        result = extract_json(response)
    except Exception as exc:
        log.warning("critic_agent: parse failed (%s); defaulting to accept", exc)
        result = {"accept": True, "issues": [], "suggestions": []}

    regen_signals = bool(result.get("regenerate_signals", False))
    regen_queries = bool(result.get("regenerate_queries", False))
    current_attempts = int(state.get("regen_attempts", 0) or 0)
    new_attempts = current_attempts + 1 if regen_signals or regen_queries else current_attempts

    return {
        "regen_attempts": new_attempts,
        "critic_result": {
            "accept": bool(result.get("accept", True)),
            "issues": list(result.get("issues", []) or []),
            "suggestions": list(result.get("suggestions", []) or []),
            "regenerate_signals": regen_signals,
            "regenerate_queries": regen_queries,
        },
    }
