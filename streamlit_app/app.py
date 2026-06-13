"""Streamlit UI for the Hyper-Personalised Gift Recommendation Agent.

Run with:
    streamlit run streamlit_app/app.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Make the project root importable when launched via `streamlit run`
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from app.graph import run_workflow  # noqa: E402
from app.utils.logger import get_logger  # noqa: E402

from streamlit_app.sections import (  # noqa: E402
    evidence_section,
    guardrail_section,
    recommendation_section,
    review_section,
    search_trace_section,
    signal_section,
    upload_section,
)

log = get_logger("streamlit_app")

st.set_page_config(
    page_title="Gift Recommendation Agent",
    layout="wide",
    page_icon="\U0001F381",
)

st.title("\U0001F381 Hyper-Personalised Gift Recommendation Agent")
st.caption(
    "Upload a contacts JSON, run the multi-step LangGraph workflow, and review "
    "the top 3 personalised gifts for each contact."
)

# ---------------------------------------------------------------------------
# Sidebar: API key configuration
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("Configuration")
    check = "\u2705"
    st.write(f"Groq API key: {check}\n\nTavily API key: {check}")
    st.caption("Keys are read from .env")

# ---------------------------------------------------------------------------
# Upload
# ---------------------------------------------------------------------------
contacts = upload_section.render()

if not contacts:
    st.info(
        "Upload a contacts JSON file to begin. A sample is in `app/data/test_contacts.json`."
    )
    st.stop()

st.success(f"Loaded {len(contacts)} contact(s) from the upload.")

# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
run = st.button("Run recommendation workflow", type="primary", use_container_width=True)

if "bundles" not in st.session_state:
    st.session_state.bundles = []

if run:
    bundles = []
    progress = st.progress(0, text="Starting workflow...")
    for idx, contact in enumerate(contacts, start=1):
        progress.progress(
            (idx - 1) / len(contacts),
            text=f"Running workflow for {contact.get('name', 'contact ' + str(idx))}...",
        )
        try:
            bundle = run_workflow(contact)
        except Exception as exc:
            st.error(f"Workflow failed for {contact.get('name')}: {exc}")
            bundle = {"contact_name": contact.get("name"), "error": str(exc)}
        bundles.append(bundle)
    progress.progress(1.0, text="Done")
    st.session_state.bundles = bundles
    log.info("Streamlit: produced %d bundle(s)", len(bundles))

if not st.session_state.bundles:
    st.warning("Click the button above to run the workflow.")
    st.stop()

# ---------------------------------------------------------------------------
# Per-contact results
# ---------------------------------------------------------------------------
for idx, bundle in enumerate(st.session_state.bundles):
    contact = contacts[idx] if idx < len(contacts) else {}
    with st.expander(
        f"\U0001F464 {bundle.get('contact_name', contact.get('name', 'Contact'))}",
        expanded=True,
    ):
        if "error" in bundle:
            st.error(bundle["error"])
            continue

        tab_signals, tab_guard, tab_search, tab_picks, tab_review, tab_debug = st.tabs(
            [
                "Profile signals",
                "Guardrails",
                "Search trace",
                "Recommendations",
                "Review",
                "Debug",
            ]
        )

        with tab_signals:
            signal_section.render(bundle)

        with tab_guard:
            guardrail_section.render(bundle)

        with tab_search:
            search_trace_section.render(bundle)

        with tab_picks:
            recommendation_section.render(bundle, contact)

        with tab_review:
            review_section.render(bundle, contact)

        with tab_debug:
            evidence_section.render(bundle)
