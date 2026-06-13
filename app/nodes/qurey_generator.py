"""Query generator node.

Converts the safe signals + gift context into 3-5 web search queries.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.services.groq_service import groq_service
from app.utils.helpers import extract_json
from app.utils.logger import get_logger

log = get_logger(__name__)

PROMPT_PATH = Path("app/prompts/query_generation.txt")

PREFERRED_STORES = [
    "Amazon",
    "Flipkart",
    "Myntra",
    "Ajio",
    "Tata CLiQ",
    "Croma",
    "FirstCry",
    "Etsy",
    "Apple",
    "Nike",
    "IKEA",
]


def qurey_generator(state):
    summary = state.get("profile_summary") or ""
    safe_signals = list(state.get("safe_signals") or [])
    contact = state.get("contact") or {}
    gift_ctx = (contact.get("gift_context") or {}) if isinstance(contact, dict) else {}
    context_blob = json.dumps(gift_ctx, indent=2)

    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = (
        template.replace("{summary}", summary)
        .replace("{signals}", json.dumps(safe_signals, indent=2))
        .replace("{context}", context_blob)
        .replace("{stores}", ", ".join(PREFERRED_STORES))
    )

    log.info("qurey_generator: generating search queries")
    response = groq_service.invoke(prompt)
    try:
        result = extract_json(response)
    except Exception as exc:
        log.error("qurey_generator: failed to parse JSON (%s)", exc)
        return {"search_queries": []}

    queries = result.get("queries") if isinstance(result, dict) else result
    if not isinstance(queries, list):
        return {"search_queries": []}

    cleaned = [str(q).strip() for q in queries if str(q).strip()]
    return {"search_queries": cleaned[:5]}
