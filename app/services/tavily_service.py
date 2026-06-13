"""Web product search using Tavily (primary) with a DuckDuckGo fallback.

The service intentionally returns lightweight ProductCandidate dicts so the
downstream validator can decide what to keep.
"""

from __future__ import annotations

import os
import re
from typing import List, Optional

from tavily import TavilyClient

from app.config import settings
from app.models.product import ProductCandidate
from app.utils.helpers import detect_currency, detect_store, parse_price
from app.utils.logger import get_logger

log = get_logger(__name__)

# Domains that should never be returned as products.
BLOCKED_DOMAINS = (
    "wikipedia.org",
    "youtube.com",
    "youtu.be",
    "reddit.com",
    "quora.com",
    "linkedin.com",
    "twitter.com",
    "x.com",
    "facebook.com",
    "instagram.com",
    "pinterest.com",
    "tiktok.com",
    "google.com",
    "bing.com",
    "duckduckgo.com",
    "yahoo.com",
)


class TavilyService:
    def __init__(self) -> None:
        self.api_key = settings.TAVILY_API_KEY or os.getenv("TAVILY_API_KEY")
        self._client: Optional[TavilyClient] = None
        if self.api_key:
            try:
                self._client = TavilyClient(api_key=self.api_key)
            except Exception as exc:  # pragma: no cover - defensive
                log.warning("Tavily client could not be initialised: %s", exc)
                self._client = None

    def is_available(self) -> bool:
        return self._client is not None

    def search_products(
        self,
        query: str,
        country: str = "India",
        max_results: int = 5,
    ) -> List[ProductCandidate]:
        """Search the web for purchasable products matching a query.

        Returns an empty list on failure so the workflow can fall back to the
        next strategy without crashing.
        """
        if self._client is not None:
            try:
                return self._tavily_search(query, country, max_results)
            except Exception as exc:
                log.warning("Tavily search failed (%s); falling back to DuckDuckGo", exc)
        return self._ddg_search(query, country, max_results)

    # ------------------------------------------------------------------
    # Tavily
    # ------------------------------------------------------------------
    def _tavily_search(
        self,
        query: str,
        country: str,
        max_results: int,
    ) -> List[ProductCandidate]:
        assert self._client is not None
        country_prompt = country or "India"
        enriched_query = (
            f"{query} buy online {country_prompt} price"
        )
        response = self._client.search(
            query=enriched_query,
            max_results=max_results,
            search_depth="advanced",
            include_answer=False,
            include_raw_content=False,
        )
        results = response.get("results", []) or []
        products: List[ProductCandidate] = []
        for item in results:
            url = item.get("url") or ""
            if not url or self._is_blocked(url):
                continue
            blob = " ".join(
                [
                    item.get("title") or "",
                    item.get("content") or "",
                ]
            )
            price = parse_price(blob)
            currency = detect_currency(blob)
            products.append(
                ProductCandidate(
                    name=item.get("title") or "Untitled product",
                    url=url,
                    store=detect_store(url),
                    snippet=(item.get("content") or "")[:400],
                    price_raw=blob if price is None else f"{currency or ''} {price}".strip(),
                    price_value=price,
                    currency=currency,
                    source_query=query,
                )
            )
        return products

    # ------------------------------------------------------------------
    # DuckDuckGo fallback
    # ------------------------------------------------------------------
    def _ddg_search(
        self,
        query: str,
        country: str,
        max_results: int,
    ) -> List[ProductCandidate]:
        try:
            from duckduckgo_search import DDGS
        except Exception as exc:
            log.error("duckduckgo_search not available: %s", exc)
            return []
        try:
            with DDGS() as ddgs:
                raw = list(
                    ddgs.text(
                        keywords=f"{query} buy online {country}",
                        max_results=max_results * 2,
                    )
                )
        except Exception as exc:
            log.error("DuckDuckGo search failed: %s", exc)
            return []

        products: List[ProductCandidate] = []
        for item in raw:
            url = item.get("href") or item.get("url") or ""
            if not url or self._is_blocked(url):
                continue
            title = item.get("title") or "Untitled product"
            snippet = item.get("body") or ""
            blob = f"{title} {snippet}"
            price = parse_price(blob)
            currency = detect_currency(blob)
            products.append(
                ProductCandidate(
                    name=title,
                    url=url,
                    store=detect_store(url),
                    snippet=snippet[:400],
                    price_raw=blob if price is None else f"{currency or ''} {price}".strip(),
                    price_value=price,
                    currency=currency,
                    source_query=query,
                )
            )
            if len(products) >= max_results:
                break
        return products

    @staticmethod
    def _is_blocked(url: str) -> bool:
        lowered = url.lower()
        return any(block in lowered for block in BLOCKED_DOMAINS)


tavily_service = TavilyService()
