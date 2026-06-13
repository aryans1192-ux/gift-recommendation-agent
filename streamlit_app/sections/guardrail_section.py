import streamlit as st


def render(bundle) -> None:
    st.subheader("Guardrails")
    signals = bundle.get("profile_signals", {}) or {}

    safe = signals.get("safe_signals", []) or signals.get("strong_signals", [])
    st.markdown("**Signals used for personalisation**")
    if safe:
        for s in safe:
            st.markdown(f"- \u2705 {s}")
    else:
        st.caption("No safe signals were available.")

    removed = signals.get("removed_signals", []) or signals.get("signals_to_avoid", [])
    st.markdown("**Signals we explicitly avoided**")
    if removed:
        for item in removed:
            if isinstance(item, dict):
                label = f"{item.get('signal', '')} — _{item.get('reason', '')}_"
            else:
                label = str(item)
            st.markdown(f"- \u26d4 {label}")
    else:
        st.caption("No signals were removed by the guardrail.")
