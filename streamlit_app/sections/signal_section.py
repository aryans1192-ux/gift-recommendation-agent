import streamlit as st

from streamlit_app.components import evidence_card


def render(bundle) -> None:
    st.subheader("Extracted profile signals")
    signals = bundle.get("profile_signals", {}) or {}
    cols = st.columns(2)
    with cols[0]:
        st.markdown("**Strong signals**")
        evidence_card.render(signals.get("strong_signals", []))
    with cols[1]:
        st.markdown("**Weak signals**")
        evidence_card.render(signals.get("weak_signals", []))

    st.markdown("**Profile summary**")
    st.write(bundle.get("profile_summary") or "_No summary captured._")
