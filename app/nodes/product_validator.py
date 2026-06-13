"""Product validator node.

Combines a rule-based layer (URL format, blocked keywords, blocked domains)
with a deterministic budget/country check. Pure code - no LLM - so the
result is always explainable.
"""

from __future__ import annotations

from typing import List

from app.models.product import ProductCandidate, ValidatedProduct
from app.services.scoring_service import budget_compatible_usd, compute_final_score
from app.services.validation_service import block_reasons
from app.utils.logger import get_logger

log = get_logger(__name__)


def _heuristic_relevance(product: ProductCandidate, safe_signals: List[str]) -> float:
    """Cheap keyword-based relevance score in case no LLM is used downstream."""
    if not safe_signals:
        return 0.4
    blob = (product.name + " " + (product.snippet or "")).lower()
    hits = sum(1 for s in safe_signals if s.lower() in blob)
    return min(1.0, 0.4 + 0.15 * hits)


def _heuristic_professionalism(product: ProductCandidate) -> float:
    blob = (product.name + " " + (product.snippet or "")).lower()
    if any(kw in blob for kw in ["premium", "executive", "professional", "luxury"]):
        return 0.9
    if any(kw in blob for kw in ["fun", "novelty", "joke", "toy", "meme"]):
        return 0.5
    return 0.75


def product_validator(state):
    raw = list(state.get("products_found") or [])
    contact = state.get("contact") or {}
    gift_ctx = (contact.get("gift_context") or {}) if isinstance(contact, dict) else {}
    budget_min = float(gift_ctx.get("budget_min") or 0)
    budget_max = float(gift_ctx.get("budget_max") or 0)
    currency = gift_ctx.get("currency") or "USD"
    country = gift_ctx.get("country") or "India"
    safe_signals = list(state.get("safe_signals") or [])

    validated: List[ValidatedProduct] = []
    for item in raw:
        try:
            product = ProductCandidate(**item)
        except Exception as exc:
            log.warning("product_validator: skipping malformed product %s", exc)
            continue

        reasons = block_reasons(product)
        if reasons:
            log.info("product_validator: dropping %s (%s)", product.url, reasons)
            continue

        vp = ValidatedProduct(
            product=product,
            relevance_score=_heuristic_relevance(product, safe_signals),
            professionalism_score=_heuristic_professionalism(product),
            budget_fit=budget_compatible_usd(product, budget_min, budget_max, currency),
            country_fit=bool(product.store) and country.lower() in (
                (product.store or "").lower(),
                (product.snippet or "").lower(),
            )
            or _store_ships_to_country(product, country),
            availability_signal="Indexed by web search",
        )
        vp.final_score = compute_final_score(vp)
        validated.append(vp.model_dump())

    validated.sort(key=lambda x: x.get("final_score", 0), reverse=True)
    log.info("product_validator: kept %d products", len(validated))
    return {"validated_products": validated}


# A tiny allow-list of stores that ship to most countries. This is intentionally
# conservative and easy to extend.
_GLOBAL_SHIPPING_STORES = {
    "amazon",
    "apple",
    "ikea",
    "lego",
    "nike",
    "etsy",
    "croma",
    "flipkart",
    "myntra",
    "ajio",
    "tatacliq",
    "firstcry",
    "lifestyle",
    "westside",
    "hamleys",
    "alibaba",
    "aliexpress",
}


def _store_ships_to_country(product: ProductCandidate, country: str) -> bool:
    store = (product.store or "").lower()
    if not store:
        return False
    if store in _GLOBAL_SHIPPING_STORES:
        return True
    return country.lower() in store
