import streamlit as st

from streamlit_app.components import confidence_badge, evidence_card, product_card


def render(bundle, contact) -> None:
    st.subheader("Top 3 recommendations")
    gifts = bundle.get("recommended_gifts", []) or []
    if not gifts:
        st.warning("No recommendations were produced. Check the search trace and critic notes.")
        return

    for gift in gifts:
        with st.container(border=True):
            cols = st.columns([1, 5])
            with cols[0]:
                st.markdown(f"**#{gift.get('rank', '?')}**")
                confidence_badge.render(gift.get("confidence_score", 0))
                st.caption(f"Risk: {gift.get('risk_level', 'low')}")
            with cols[1]:
                product_card.render(gift)
                st.markdown("**Why this gift**")
                st.write(gift.get("why_this_gift", ""))
                st.markdown("**Personalisation reasoning**")
                evidence_card.render(gift.get("personalisation_reasoning", []))
                st.markdown("**Personalised message**")
                st.info(gift.get("personalised_message") or "_No message was generated._")
                if gift.get("assumptions"):
                    with st.expander("Assumptions"):
                        evidence_card.render(gift.get("assumptions", []))
