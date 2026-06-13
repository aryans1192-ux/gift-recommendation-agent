"""Message generator node.

Writes a short, warm, professional note for each ranked gift.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from app.services.groq_service import groq_service
from app.utils.logger import get_logger

log = get_logger(__name__)

PROMPT_PATH = Path("app/prompts/message_generation.txt")

DEFAULT_TONE = "warm, professional, and concise"


def _fallback_message(contact: dict, gift: dict) -> str:
    name = contact.get("name", "there").split(" ")[0]
    rel = (contact.get("relationship_context") or {}).get("relationship_type", "your work together")
    return (
        f"Hi {name}, I really enjoyed our last conversation and wanted to send a "
        f"small token to mark {rel}. Hope this comes in handy - looking forward "
        f"to staying in touch."
    )


def message_generator(state):
    ranked = list(state.get("ranked_products") or [])
    contact = state.get("contact") or {}
    rel_ctx = contact.get("relationship_context") or {}

    template = PROMPT_PATH.read_text(encoding="utf-8")

    out: List[dict] = []
    for gift in ranked:
        prompt = (
            template.replace("{tone}", DEFAULT_TONE)
            .replace("{name}", contact.get("name", ""))
            .replace("{role}", contact.get("role", ""))
            .replace("{company}", contact.get("company", ""))
            .replace("{relationship_type}", rel_ctx.get("relationship_type", ""))
            .replace("{last_interaction}", rel_ctx.get("last_interaction", ""))
            .replace("{business_goal}", rel_ctx.get("business_goal", ""))
            .replace("{gift_name}", gift.get("gift_name", ""))
            .replace("{why}", gift.get("why_this_gift", ""))
        )
        try:
            message = groq_service.invoke(prompt).strip()
            if not message:
                raise ValueError("empty model response")
        except Exception as exc:
            log.warning("message_generator: fallback message (%s)", exc)
            message = _fallback_message(contact, gift)

        # strip accidental code fences / quotes the model sometimes returns
        message = message.strip().strip('"').strip("`").strip()
        gift_with_message = dict(gift)
        gift_with_message["personalised_message"] = message
        out.append(gift_with_message)

    return {"personalized_messages": out, "ranked_products": out}
