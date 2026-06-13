"""Product search node.

Runs the generated queries against the Tavily search service (with
DuckDuckGo fallback) and collects the union of unique product candidates.
"""

from __future__ import annotations

from typing import Dict, List

from app.config import settings
from app.models.product import ProductCandidate
from app.services.tavily_service import tavily_service
from app.utils.logger import get_logger

log = get_logger(__name__)


def _dedupe(products: List[ProductCandidate]) -> List[ProductCandidate]:
    seen: Dict[str, ProductCandidate] = {}
    for p in products:
        key = (p.url or "").lower()
        if not key:
            continue
        if key not in seen:
            seen[key] = p
    return list(seen.values())


def product_search(state):
    queries = list(state.get("search_queries") or [])
    contact = state.get("contact") or {}
    country = (
        (contact.get("gift_context") or {}).get("country")
        if isinstance(contact, dict)
        else None
    ) or "India"

    if not queries:
        log.warning("product_search: no queries to run")
        return {"products_found": []}

    all_products: List[ProductCandidate] = []
    for query in queries:
        try:
            found = tavily_service.search_products(
                query=query,
                country=country,
                max_results=settings.PRODUCTS_PER_QUERY,
            )
        except Exception as exc:
            log.error("product_search: query failed (%s) for %s", exc, query)
            found = []
        log.info("product_search: query %r returned %d results", query, len(found))
        all_products.extend(found)

    unique = _dedupe(all_products)
    log.info("product_search: %d unique products", len(unique))
    return {"products_found": [p.model_dump() for p in unique]}
