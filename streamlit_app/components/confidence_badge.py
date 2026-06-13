import streamlit as st


def render(score: float) -> None:
    score = max(0.0, min(1.0, float(score or 0)))
    if score >= 0.8:
        label, color = "High", "#16a34a"
    elif score >= 0.6:
        label, color = "Medium", "#ca8a04"
    elif score >= 0.4:
        label, color = "Low", "#ea580c"
    else:
        label, color = "Very low", "#b91c1c"
    st.markdown(
        f"<span style='background:{color};color:white;padding:2px 8px;"
        f"border-radius:6px;font-size:12px'>Confidence: {label} ({score:.2f})</span>",
        unsafe_allow_html=True,
    )
