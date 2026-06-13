"""Integration tests that exercise the full LangGraph workflow.

These tests are SKIPPED by default because they require live GROQ and
TAVILY credentials. Set RUN_LIVE_TESTS=1 to enable.
"""

import json
import os
from pathlib import Path

import pytest

from app.graph import run_workflow

pytestmark = pytest.mark.skipif(
    not os.getenv("RUN_LIVE_TESTS"),
    reason="set RUN_LIVE_TESTS=1 to run live integration tests",
)


def test_workflow_end_to_end():
    sample = Path("app/data/test_contacts.json")
    contacts = json.loads(sample.read_text(encoding="utf-8"))
    contact = contacts[0]
    bundle = run_workflow(contact)
    assert bundle["contact_name"] == contact["name"]
    assert "recommended_gifts" in bundle
    assert len(bundle["recommended_gifts"]) <= 3
    for gift in bundle["recommended_gifts"]:
        assert gift["product_url"].startswith("http")
        assert gift["personalised_message"]
