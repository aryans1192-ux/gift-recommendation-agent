"""Tests for the critic agent node.

Verifies routing logic, regen_attempts tracking, and critic output parsing.
Does not require network or LLM access.
"""

from app.nodes.critic_agent import critic_agent
from app.services.groq_service import groq_service


def _make_state(**overrides):
    return {
        "contact": {
            "name": "Aarav Mehta",
            "role": "VP Sales",
            "company": "Acme Corp",
            "location": "Bengaluru, India",
            "gift_context": {
                "occasion": "Post-meeting thank you",
                "budget_min": 3000,
                "budget_max": 5000,
                "currency": "INR",
                "country": "India",
            },
        },
        "safe_signals": ["Cricket", "Revenue leadership", "SaaS GTM"],
        "ranked_products": [
            {
                "gift_name": "Premium Cricket Bat",
                "product_url": "https://amazon.in/dp/test",
                "store": "Amazon",
                "estimated_price": "Rs. 3,999",
                "why_this_gift": "Matches cricket interest",
                "confidence_score": 0.85,
                "risk_level": "low",
            }
        ],
        "regen_attempts": 0,
        **overrides,
    }


def test_critic_accepts_valid_bundle(monkeypatch):
    """When the LLM accepts, critic_result should have accept=True and no regen flags."""

    def mock_invoke(_prompt):
        return '{"accept": true, "issues": [], "suggestions": [], "regenerate_signals": false, "regenerate_queries": false}'

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = critic_agent(_make_state())
    assert out["critic_result"]["accept"] is True
    assert out["critic_result"]["regenerate_signals"] is False
    assert out["critic_result"]["regenerate_queries"] is False
    assert out["regen_attempts"] == 0


def test_critic_requests_signal_regen(monkeypatch):
    """When the LLM says regenerate_signals, regen_attempts should increment."""

    def mock_invoke(_prompt):
        return '{"accept": false, "issues": ["Weak signals"], "suggestions": ["Re-extract"], "regenerate_signals": true, "regenerate_queries": false}'

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = critic_agent(_make_state(regen_attempts=0))
    assert out["critic_result"]["regenerate_signals"] is True
    assert out["regen_attempts"] == 1


def test_critic_requests_query_regen(monkeypatch):
    """When the LLM says regenerate_queries, regen_attempts should increment."""

    def mock_invoke(_prompt):
        return '{"accept": false, "issues": ["Bad queries"], "suggestions": ["Re-search"], "regenerate_signals": false, "regenerate_queries": true}'

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = critic_agent(_make_state(regen_attempts=1))
    assert out["critic_result"]["regenerate_queries"] is True
    assert out["regen_attempts"] == 2


def test_critic_accumulates_regen_attempts(monkeypatch):
    """regen_attempts should accumulate across regeneration cycles."""

    def mock_invoke(_prompt):
        return '{"accept": false, "issues": ["Weak"], "suggestions": ["Fix"], "regenerate_signals": true, "regenerate_queries": false}'

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = critic_agent(_make_state(regen_attempts=2))
    assert out["regen_attempts"] == 3


def test_critic_does_not_increment_on_accept(monkeypatch):
    """When accepted, regen_attempts should stay the same."""

    def mock_invoke(_prompt):
        return '{"accept": true, "issues": [], "suggestions": [], "regenerate_signals": false, "regenerate_queries": false}'

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = critic_agent(_make_state(regen_attempts=1))
    assert out["regen_attempts"] == 1


def test_critic_fallback_on_parse_failure(monkeypatch):
    """When the LLM returns unparseable output, default to accept and no regen."""

    def mock_invoke(_prompt):
        return "not valid json at all"

    monkeypatch.setattr(groq_service, "invoke", mock_invoke)
    out = critic_agent(_make_state(regen_attempts=1))
    assert out["critic_result"]["accept"] is True
    assert out["critic_result"]["regenerate_signals"] is False
    assert out["critic_result"]["regenerate_queries"] is False
    assert out["regen_attempts"] == 1  # no increment on parse failure
