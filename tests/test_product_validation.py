"""Tests for the product validator node.

Covers rule-based blocking, budget fitting, heuristic scoring, and edge cases.
No network or LLM access required.
"""

from app.nodes.product_validator import product_validator
from app.utils.constants import INAPPROPRIATE_GIFT_KEYWORDS
from app.services.validation_service import (
    block_reasons,
    contains_inappropriate_keyword,
    looks_like_valid_url,
)
from app.models.product import ProductCandidate


def _make_product(**overrides) -> dict:
    defaults = {
        "name": "Premium Cricket Bat",
        "url": "https://amazon.in/dp/abc123",
        "store": "Amazon",
        "price_raw": "Rs. 3,999",
        "price_value": 3999.0,
        "currency": "INR",
        "snippet": "A high-quality cricket bat for professionals",
    }
    defaults.update(overrides)
    return defaults


def _make_state(products=None, **overrides):
    products_found = products if products is not None else [_make_product()]
    return {
        "products_found": products_found,
        "contact": {
            "name": "Aarav Mehta",
            "role": "VP Sales",
            "company": "Acme Corp",
            "gift_context": {
                "occasion": "Post-meeting thank you",
                "budget_min": 3000,
                "budget_max": 5000,
                "currency": "INR",
                "country": "India",
            },
        },
        "safe_signals": ["Cricket", "Revenue leadership", "SaaS GTM"],
        **overrides,
    }


def test_validates_clean_product():
    """A valid product within budget should pass validation with a positive score."""
    out = product_validator(_make_state())
    validated = out.get("validated_products", [])
    assert len(validated) == 1
    assert validated[0]["budget_fit"] is True
    assert validated[0]["final_score"] > 0


def test_blocks_inappropriate_keyword():
    """Products with inappropriate keywords should be blocked entirely."""
    prod = _make_product(name="A premium wine gift set")
    out = product_validator(_make_state(products=[prod]))
    assert len(out.get("validated_products", [])) == 0


def test_blocks_invalid_url():
    """Products without a valid URL should be blocked."""
    prod = _make_product(url="not-a-url")
    out = product_validator(_make_state(products=[prod]))
    assert len(out.get("validated_products", [])) == 0


def test_blocks_linkedin_url():
    """Products with LinkedIn URLs should be blocked."""
    prod = _make_product(url="https://linkedin.com/in/someone")
    out = product_validator(_make_state(products=[prod]))
    assert len(out.get("validated_products", [])) == 0


def test_prioritizes_higher_scores():
    """Products with better signal fit should score higher."""
    good = _make_product(
        name="Premium Cricket Gear Executive Set",
        price_value=4000,
        snippet="cricket revenue leadership premium",
    )
    ok = _make_product(
        name="Generic office mug",
        url="https://amazon.in/dp/mug",
        price_value=4000,
        snippet="office mug",
    )
    out = product_validator(_make_state(products=[ok, good]))
    validated = out.get("validated_products", [])
    assert len(validated) == 2
    assert validated[0]["final_score"] >= validated[1]["final_score"]


def test_empty_products_list():
    """Empty products list should return empty validated list."""
    out = product_validator(_make_state(products=[]))
    assert out.get("validated_products", []) == []


def test_budget_mismatch_scores_lower():
    """Products far outside budget should have budget_fit=False, impacting the score."""
    cheap = _make_product(name="Cheap keychain", price_value=100, snippet="keychain")
    out = product_validator(_make_state(products=[cheap]))
    assert len(out.get("validated_products", [])) == 1
    vp = out["validated_products"][0]
    # 100 INR is below 3000, so budget_fit should be False
    assert vp["budget_fit"] is False


def test_respects_max_recommendations_context():
    """Test that multiple products are all validated and sorted."""
    products = [_make_product(name=f"Product {i}", url=f"https://amazon.in/dp/{i}") for i in range(5)]
    out = product_validator(_make_state(products=products))
    validated = out.get("validated_products", [])
    assert len(validated) == 5
    # Should be sorted by final_score descending
    scores = [v["final_score"] for v in validated]
    assert scores == sorted(scores, reverse=True)
