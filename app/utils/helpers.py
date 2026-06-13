"""Helper utilities used across nodes and services."""

from __future__ import annotations

import json
import re
from typing import Any, Optional


def extract_json(text: str) -> Any:
    """Extract a JSON object or list from a model response.

    Handles:
    * raw JSON
    * ```json ... ``` fenced code blocks
    * leading/trailing prose around the JSON
    """
    if text is None:
        raise ValueError("Empty model response")

    cleaned = text.strip()
    cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    # Try to parse directly first
    try:
        return json.loads(cleaned)
    except Exception:
        pass

    # Try object slice
    obj_start = cleaned.find("{")
    obj_end = cleaned.rfind("}")
    if obj_start != -1 and obj_end != -1 and obj_end > obj_start:
        candidate = cleaned[obj_start : obj_end + 1]
        try:
            return json.loads(candidate)
        except Exception:
            pass

    # Try array slice
    arr_start = cleaned.find("[")
    arr_end = cleaned.rfind("]")
    if arr_start != -1 and arr_end != -1 and arr_end > arr_start:
        candidate = cleaned[arr_start : arr_end + 1]
        try:
            return json.loads(candidate)
        except Exception as e:
            raise ValueError(f"Could not parse JSON from model output: {e}")

    raise ValueError("No JSON object or array found in model response")


_PRICE_PATTERNS = [
    re.compile(r"(?P<sym>Rs\.?|INR|\$|USD|EUR|GBP|GBP|CAD|AUD|SGD|AED|JPY|\u20ac|\u00a3|\u00a5|C\$|A\$|S\$)\s*([0-9][0-9,\.]*)", re.IGNORECASE),
    re.compile(r"([0-9][0-9,\.]*)\s*(?P<sym>Rs\.?|INR|\$|USD|EUR|GBP|CAD|AUD|SGD|AED|JPY)", re.IGNORECASE),
]


def parse_price(blob: str) -> Optional[float]:
    """Extract a numeric price from a free-form string like 'Rs. 3,499' or '$49.99'."""
    if not blob:
        return None
    for pattern in _PRICE_PATTERNS:
        m = pattern.search(blob)
        if m:
            raw = m.group(2) if m.group(2) else m.group(1)
            try:
                return float(raw.replace(",", ""))
            except Exception:
                continue
    return None


def detect_currency(blob: str) -> Optional[str]:
    if not blob:
        return None
    lowered = blob.lower()
    if "rs" in lowered or "inr" in lowered or "\u20b9" in blob:
        return "INR"
    if "$" in blob or "usd" in lowered:
        return "USD"
    if "\u20ac" in blob or "eur" in lowered:
        return "EUR"
    if "\u00a3" in blob or "gbp" in lowered:
        return "GBP"
    if "c$" in lowered or "cad" in lowered:
        return "CAD"
    if "a$" in lowered or "aud" in lowered:
        return "AUD"
    if "s$" in lowered or "sgd" in lowered:
        return "SGD"
    if "aed" in lowered:
        return "AED"
    if "jpy" in lowered or "\u00a5" in blob:
        return "JPY"
    return None


def detect_store(url: str) -> Optional[str]:
    if not url:
        return None
    try:
        host = url.split("/")[2].lower()
    except Exception:
        return None
    for store in [
        "amazon",
        "flipkart",
        "myntra",
        "ajio",
        "tatacliq",
        "croma",
        "bigbasket",
        "firstcry",
        "etsy",
        "nike",
        "apple",
        "ikea",
        "westside",
        "lifestyle",
        "lego",
        "hamleys",
        "alibaba",
        "aliexpress",
    ]:
        if store in host:
            return store.title()
    return host


def normalise_text(value: Any, max_len: int = 240) -> str:
    """Compact and truncate free text safely."""
    if value is None:
        return ""
    text = str(value).strip()
    text = re.sub(r"\s+", " ", text)
    if len(text) > max_len:
        text = text[: max_len - 1] + "\u2026"
    return text
