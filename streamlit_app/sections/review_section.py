import streamlit as st


def render(bundle, contact) -> None:
    st.subheader("Human review")
    review = bundle.get("human_review", {}) or {}
    st.markdown(f"**Status:** `{review.get('status', 'pending_review')}`")

    cols = st.columns(4)
    with cols[0]:
        if st.button("Approve", key=f"approve-{contact.get('name')}"):
            st.session_state.setdefault("approvals", []).append(contact.get("name"))
            st.success(f"Approved recommendations for {contact.get('name')}")
    with cols[1]:
        if st.button("Reject", key=f"reject-{contact.get('name')}"):
            st.session_state.setdefault("rejections", []).append(contact.get("name"))
            st.error(f"Rejected recommendations for {contact.get('name')}")
    with cols[2]:
        if st.button("Regenerate", key=f"regen-{contact.get('name')}"):
            st.session_state.setdefault("regenerations", []).append(contact.get("name"))
            st.info(f"Marked {contact.get('name')} for regeneration")
    with cols[3]:
        comment = st.text_input(
            "Reviewer comment",
            key=f"comment-{contact.get('name')}",
            label_visibility="collapsed",
            placeholder="Optional comment",
        )
        if comment:
            st.caption(f"Comment saved: {comment}")

    st.caption(
        "These actions update session state only. In production they would "
        "call POST /review on the FastAPI server to persist the decision."
    )
