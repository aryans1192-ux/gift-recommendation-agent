"""Rule-based validation layer applied on top of LLM-based scoring."""

from __future__ import annotations

import re
from typing import List

from app.models.product import ProductCandidate
from app.utils.constants import INAPPROPRIATE_GIFT_KEYWORDS, PREFERRED_STORES


def contains_inappropriate_keyword(text: str) -> bool:
    if not text:
        return False
    lowered = text.lower()
    return any(kw in lowered for kw in INAPPROPRIATE_GIFT_KEYWORDS)


def is_preferred_store(product: ProductCandidate) -> bool:
    if not product.store:
        return False
    return product.store.lower() in {s.lower() for s in PREFERRED_STORES}


_URL_RE = re.compile(r"^https?://[^\s]+$")


def looks_like_valid_url(url: str) -> bool:
    return bool(url) and bool(_URL_RE.match(url))


def block_reasons(product: ProductCandidate) -> List[str]:
    """Return a list of human-readable reasons the product must be rejected."""
    reasons: List[str] = []
    blob = f"{product.name} {product.snippet or ''}"
    if contains_inappropriate_keyword(blob):
        reasons.append("Contains inappropriate or overly personal keywords")
    if not looks_like_valid_url(product.url):
        reasons.append("Invalid or missing product URL")
    if product.url and "linkedin.com" in product.url.lower():
        reasons.append("Source is LinkedIn, not a product page")
    return reasons
