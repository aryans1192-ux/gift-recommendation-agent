"""Smoke tests that do not require network or LLM access.

Run with: pytest tests/test_workflow_smoke.py
"""

from app.models.contact import Contact
from app.services.scoring_service import format_price, to_usd
from app.services.validation_service import block_reasons, contains_inappropriate_keyword, looks_like_valid_url
from app.utils.helpers import detect_store, parse_price
from app.models.product import ProductCandidate


def test_price_parsing_inr():
    assert parse_price("Rs. 3,499") == 3499.0
    assert parse_price("INR 2999") == 2999.0
    assert parse_price("$49.99") == 49.99


def test_price_parsing_unhappy():
    assert parse_price("no price here") is None


def test_currency_detection():
    assert parse_price("Rs. 1,000") == 1000.0


def test_format_price():
    assert "3,499" in format_price(3499, "INR")
    assert "49" in format_price(49.99, "USD")


def test_to_usd():
    assert to_usd(100, "USD") == 100.0
    assert to_usd(100, "INR") == 1.2


def test_url_validation():
    assert looks_like_valid_url("https://amazon.in/dp/abc")
    assert not looks_like_valid_url("not a url")


def test_inappropriate_keyword_detection():
    assert contains_inappropriate_keyword("A premium wine gift")
    assert not contains_inappropriate_keyword("A premium cricket bat")


def test_store_detection():
    assert detect_store("https://www.amazon.in/dp/abc").lower() == "amazon"
    assert detect_store("https://flipkart.com/p/abc").lower() == "flipkart"


def test_block_reasons_clean():
    p = ProductCandidate(
        name="Premium cricket bat",
        url="https://www.amazon.in/dp/abc",
        store="Amazon",
    )
    assert block_reasons(p) == []


def test_block_reasons_bad():
    p = ProductCandidate(
        name="Wine bottle",
        url="not-a-url",
        store=None,
    )
    reasons = block_reasons(p)
    assert any("Invalid" in r for r in reasons)


def test_contact_round_trip():
    payload = {
        "name": "Aarav Mehta",
        "role": "VP Sales",
        "company": "Acme Corp",
        "location": "Bengaluru, India",
        "linkedin_profile": {
            "headline": "VP Sales at Acme Corp",
            "recent_posts": ["Cricket is great"],
            "engaged_topics": ["Cricket"],
        },
        "gift_context": {
            "budget_min": 3000,
            "budget_max": 5000,
            "currency": "INR",
            "country": "India",
        },
    }
    contact = Contact(**payload)
    assert contact.gift_context.budget_max == 5000
