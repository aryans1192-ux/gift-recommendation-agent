"""Ranking engine node.

Takes the validated products and asks the LLM to pick the top 3 with
explanations. Falls back to the deterministic score if the LLM fails.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from app.config import settings
from app.models.recommendation import GiftRecommendation
from app.services.groq_service import groq_service
from app.services.scoring_service import format_price
from app.utils.helpers import extract_json
from app.utils.logger import get_logger

log = get_logger(__name__)

PROMPT_PATH = Path("app/prompts/ranking.txt")


def _deterministic_fallback(validated: List[dict], max_k: int) -> List[GiftRecommendation]:
    out: List[GiftRecommendation] = []
    for idx, item in enumerate(validated[:max_k], start=1):
        product = item.get("product", {})
        price = format_price(product.get("price_value"), product.get("currency"))
        out.append(
            GiftRecommendation(
                rank=idx,
                gift_name=product.get("name", "Untitled gift"),
                product_url=product.get("url", ""),
                store=product.get("store"),
                estimated_price=price,
                why_this_gift="Selected based on the highest combined score across relevance, professionalism, budget fit and country fit.",
                personalisation_reasoning=[
                    f"Final score: {item.get('final_score', 0):.2f}",
                    f"Relevance: {item.get('relevance_score', 0):.2f}",
                    f"Professionalism: {item.get('professionalism_score', 0):.2f}",
                ],
                personalised_message="",  # filled in by the message generator
                confidence_score=float(item.get("final_score", 0.5)),
                risk_level=item.get("risk_level", "low"),
                assumptions=["Used deterministic fallback ranking because the LLM ranker was unavailable."],
            )
        )
    return out


def ranking_engine(state):
    validated = list(state.get("validated_products") or [])
    contact = state.get("contact") or {}
    safe_signals = list(state.get("safe_signals") or [])
    max_k = settings.MAX_RECOMMENDATIONS or 3

    if not validated:
        log.warning("ranking_engine: no validated products to rank")
        return {"ranked_products": []}

    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = (
        template.replace("{max_k}", str(max_k))
        .replace("{profile}", json.dumps(contact, indent=2))
        .replace("{context}", json.dumps(contact.get("gift_context", {}), indent=2))
        .replace(
            "{products}",
            json.dumps(
                [
                    {
                        "name": v.get("product", {}).get("name"),
                        "url": v.get("product", {}).get("url"),
                        "store": v.get("product", {}).get("store"),
                        "price": v.get("product", {}).get("price_raw"),
                        "snippet": v.get("product", {}).get("snippet"),
                        "score": v.get("final_score"),
                    }
                    for v in validated[: settings.MAX_PRODUCTS_CONSIDERED]
                ],
                indent=2,
            ),
        )
    )

    log.info("ranking_engine: asking LLM to rank %d products", len(validated))
    response = groq_service.invoke(prompt)

    try:
        result = extract_json(response)
    except Exception as exc:
        log.error("ranking_engine: JSON parse failed (%s) - using fallback", exc)
        recs = _deterministic_fallback(validated, max_k)
        return {"ranked_products": [r.model_dump() for r in recs]}

    raw_recs = result.get("recommendations") if isinstance(result, dict) else result
    if not isinstance(raw_recs, list) or not raw_recs:
        log.warning("ranking_engine: empty LLM output - using fallback")
        recs = _deterministic_fallback(validated, max_k)
        return {"ranked_products": [r.model_dump() for r in recs]}

    recs: List[GiftRecommendation] = []
    for idx, item in enumerate(raw_recs[:max_k], start=1):
        if not isinstance(item, dict):
            continue
        url = item.get("product_url") or ""
        name = item.get("gift_name") or "Untitled gift"
        if not url:
            continue
        recs.append(
            GiftRecommendation(
                rank=idx,
                gift_name=str(name)[:200],
                product_url=url,
                store=item.get("store"),
                estimated_price=item.get("estimated_price"),
                why_this_gift=item.get("why_this_gift", ""),
                personalisation_reasoning=[
                    str(r) for r in (item.get("personalisation_reasoning") or [])
                ]
                or [f"Aligned with safe signals: {', '.join(safe_signals[:3])}"],
                personalised_message="",
                confidence_score=float(item.get("confidence_score", 0.5) or 0.5),
                risk_level=str(item.get("risk_level", "low")),
                assumptions=[str(a) for a in (item.get("assumptions") or [])],
            )
        )

    if not recs:
        recs = _deterministic_fallback(validated, max_k)

    return {"ranked_products": [r.model_dump() for r in recs]}
