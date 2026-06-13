"""Tests for the ranking engine node.

Covers deterministic fallback behaviour, LLM path, and edge cases.
No network or LLM access required — monkeypatches the groq service.
"""

from app.nodes.ranking_engine import ranking_engine
from app.services.groq_service import groq_service
from app.models.product import ProductCandidate, ValidatedProduct


def _validated_products(n: int = 3) -> list:
    products = []
    for i in range(n):
        prod = ProductCandidate(
            name=f"Test gift {i}",
            url=f"https://amazon.in/dp/test{i}",
            store="Amazon",
            price_raw=f"Rs. {1000 + i * 500}",
            price_value=1000 + i * 500,
            currency="INR",
            snippet=f"A great test gift option number {i}",
        )
        vp = ValidatedProduct(
            product=prod,
            relevance_score=0.5 + i * 0.15,
            professionalism_score=0.7,
            budget_fit=True,
            country_fit=True,
            final_score=0.5 + i * 0.15,
        )
        products.append(vp.model_dump())
    return products


def _make_state(validated=None, **overrides):
    if validated is None:
        validated = _validated_products(3)
    validated_products = validated if validated is not None else _validated_products(3)
    return {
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
        "safe_signals": ["Cricket", "Revenue leadership"],
        "validated_products": validated_products,
        **overrides,
    }


def test_deterministic_fallback_no_llm(monkeypatch):
    """When the LLM returns unparseable output, fallback uses final_score sorting."""

    def mock_invoke(_prompt):
        return "garbage output that extract_json cannot parse"

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = ranking_engine(_make_state())
    ranked = out.get("ranked_products", [])
    assert len(ranked) > 0
    # Fallback uses the validated products directly
    assert all(r.get("product_url") for r in ranked)
    assert all("deterministic" in str(r.get("assumptions", [])).lower() for r in ranked)


def test_llm_ranking_parses_correctly(monkeypatch):
    """When the LLM returns valid JSON, parse and return recommendations."""

    def mock_invoke(_prompt):
        return """{
            "recommendations": [
                {
                    "gift_name": "Cricket bat",
                    "product_url": "https://amazon.in/dp/test0",
                    "store": "Amazon",
                    "estimated_price": "Rs. 3,999",
                    "why_this_gift": "Matches cricket interest",
                    "personalisation_reasoning": ["Interest in cricket"],
                    "confidence_score": 0.9,
                    "risk_level": "low",
                    "assumptions": ["Interest inferred from posts"]
                }
            ]
        }"""

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = ranking_engine(_make_state())
    ranked = out.get("ranked_products", [])
    assert len(ranked) == 1
    assert ranked[0]["gift_name"] == "Cricket bat"
    assert ranked[0]["product_url"] == "https://amazon.in/dp/test0"
    assert ranked[0]["confidence_score"] == 0.9


def test_llm_ranking_removes_rankless_items(monkeypatch):
    """If LLM returns items without a product_url, they should be skipped."""

    def mock_invoke(_prompt):
        return """{
            "recommendations": [
                {
                    "gift_name": "Valid gift",
                    "product_url": "https://amazon.in/dp/valid",
                    "why_this_gift": "Good fit",
                    "personalisation_reasoning": ["Reason"],
                    "confidence_score": 0.8,
                    "risk_level": "low"
                },
                {
                    "gift_name": "No URL gift",
                    "product_url": "",
                    "why_this_gift": "No link",
                    "personalisation_reasoning": ["Reason"],
                    "confidence_score": 0.5,
                    "risk_level": "low"
                }
            ]
        }"""

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = ranking_engine(_make_state())
    ranked = out.get("ranked_products", [])
    assert len(ranked) == 1
    assert ranked[0]["gift_name"] == "Valid gift"


def test_empty_validated_products():
    """When there are no validated products, return an empty list."""
    out = ranking_engine(_make_state(validated=[]))
    assert out.get("ranked_products", []) == []


def test_llm_returns_empty_recommendations(monkeypatch):
    """When LLM returns empty recommendations, fallback to deterministic."""

    def mock_invoke(_prompt):
        return '{"recommendations": []}'

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = ranking_engine(_make_state())
    ranked = out.get("ranked_products", [])
    # Fallback should have kicked in
    assert len(ranked) > 0
