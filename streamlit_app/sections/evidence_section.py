import streamlit as st


def render(state) -> None:
    st.subheader("Agent trace")
    if not state:
        st.caption("No state captured.")
        return
    for key, value in state.items():
        if key in {"contact"}:
            continue
        with st.expander(key, expanded=False):
            st.json(value)
