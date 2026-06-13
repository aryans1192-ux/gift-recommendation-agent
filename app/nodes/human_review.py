"""Human review node.

Sets the bundle in a "pending_review" state and exposes the actions a human
can take. The Streamlit UI calls this state to render approve/reject buttons.
"""

from __future__ import annotations

from app.utils.logger import get_logger

log = get_logger(__name__)


def human_review(state):
    log.info("human_review: bundle ready for review")
    return {
        "review_status": "pending_review",
        "available_actions": ["approve", "reject", "edit", "regenerate"],
    }


def apply_review_action(state, action: str, edited_gifts=None, comment: str = ""):
    """Apply a human decision to the bundle.

    This is a helper used by the API and the UI, not a LangGraph node.
    """
    action = (action or "").lower()
    if action == "approve":
        return {"review_status": "approved", "review_comment": comment}
    if action == "reject":
        return {"review_status": "rejected", "review_comment": comment}
    if action == "edit" and edited_gifts:
        return {
            "review_status": "edited",
            "ranked_products": edited_gifts,
            "personalized_messages": edited_gifts,
            "review_comment": comment,
        }
    if action == "regenerate":
        return {"review_status": "regenerate", "review_comment": comment}
    return {"review_status": "pending_review", "review_comment": comment}
