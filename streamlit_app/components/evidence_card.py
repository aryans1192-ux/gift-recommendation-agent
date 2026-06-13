import streamlit as st


def render(bullets) -> None:
    bullets = list(bullets or [])
    if not bullets:
        st.caption("No evidence available")
        return
    for b in bullets:
        st.markdown(f"- {b}")
