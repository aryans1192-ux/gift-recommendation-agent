import streamlit as st


def render(gift) -> None:
    st.markdown(f"### {gift.get('gift_name', 'Untitled gift')}")
    cols = st.columns([2, 1])
    with cols[0]:
        st.write(gift.get("why_this_gift", ""))
        st.markdown(
            f"[Open product page]({gift.get('product_url', '#')}) "
            f"\u00b7 {gift.get('store') or 'unknown store'}"
        )
    with cols[1]:
        st.metric("Estimated price", gift.get("estimated_price") or "n/a")
