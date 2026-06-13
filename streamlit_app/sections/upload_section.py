import json
from typing import List

import streamlit as st


def render() -> List[dict]:
    """Render the upload widget and return a list of contact dicts (possibly empty)."""
    st.subheader("1. Upload contacts")
    cols = st.columns([3, 1])
    with cols[0]:
        uploaded = st.file_uploader(
            "Upload a contacts JSON file",
            type=["json"],
            help="Top-level array of contacts or a single contact object.",
        )
    with cols[1]:
        use_sample = st.button("Use sample input")

    if uploaded is not None:
        try:
            data = json.loads(uploaded.read().decode("utf-8"))
        except Exception as exc:
            st.error(f"Could not parse JSON: {exc}")
            return []
        return _as_list(data)

    if use_sample:
        try:
            from pathlib import Path

            sample = Path("app/data/test_contacts.json")
            data = json.loads(sample.read_text(encoding="utf-8"))
            return _as_list(data)
        except Exception as exc:
            st.error(f"Could not load sample: {exc}")
            return []

    return []


def _as_list(data) -> List[dict]:
    if isinstance(data, dict):
        return [data]
    if isinstance(data, list):
        return [d for d in data if isinstance(d, dict)]
    return []
