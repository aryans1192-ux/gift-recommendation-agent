import streamlit as st


def render(bundle) -> None:
    st.subheader("Search trace")
    trace = bundle.get("search_trace", {}) or {}
    queries = trace.get("queries_used", []) or []
    st.markdown(f"**Products considered:** {trace.get('products_considered_count', 0)}")
    st.markdown("**Queries used**")
    for q in queries:
        st.markdown(f"- `{q}`")
    if not queries:
        st.caption("No queries were generated for this contact.")
