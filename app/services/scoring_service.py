"""Deterministic scoring utilities used by the validator and ranker."""

from __future__ import annotations

from typing import Optional

from app.models.product import ProductCandidate, ValidatedProduct
from app.utils.constants import CURRENCY_SYMBOLS, FX_TO_USD


def to_usd(value: Optional[float], currency: Optional[str]) -> Optional[float]:
    if value is None:
        return None
    rate = FX_TO_USD.get((currency or "USD").upper(), 1.0)
    return round(value * rate, 2)


def budget_compatible_usd(
    product: ProductCandidate,
    budget_min: float,
    budget_max: float,
    budget_currency: str,
) -> bool:
    """Convert product price to USD then compare to the user budget expressed in USD."""
    price_usd = to_usd(product.price_value, product.currency)
    if price_usd is None:
        # Conservative default: if we cannot read the price we say it might fit.
        return True
    min_usd = to_usd(budget_min, budget_currency) or 0.0
    max_usd = to_usd(budget_max, budget_currency) or float("inf")
    return min_usd <= price_usd <= max_usd


def format_price(value: Optional[float], currency: Optional[str]) -> str:
    if value is None:
        return "Price unavailable"
    code = (currency or "USD").upper()
    symbol = CURRENCY_SYMBOLS.get(code, code)
    if code in {"INR"}:
        return f"{symbol} {value:,.0f}"
    return f"{symbol} {value:,.2f}".strip()


def compute_final_score(vp: ValidatedProduct) -> float:
    """Combine relevance, professionalism and budget fit into a single score."""
    relevance = max(0.0, min(1.0, vp.relevance_score))
    prof = max(0.0, min(1.0, vp.professionalism_score))
    budget_bonus = 0.15 if vp.budget_fit else -0.10
    country_bonus = 0.05 if vp.country_fit else -0.05
    raw = 0.55 * relevance + 0.30 * prof + budget_bonus + country_bonus
    return round(max(0.0, min(1.0, raw)), 3)
