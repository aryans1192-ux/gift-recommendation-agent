from typing import List, Optional
from pydantic import BaseModel, Field

from app.models.recommendation import GiftRecommendation


class ReviewAction(BaseModel):
    """Action requested by a human reviewer on a recommendation bundle."""
    contact_name: str
    action: str = Field(description="One of: approve, reject, edit, regenerate")
    edited_gifts: Optional[List[GiftRecommendation]] = None
    comment: Optional[str] = None


class ReviewResult(BaseModel):
    contact_name: str
    final_status: str
    final_gifts: List[GiftRecommendation] = Field(default_factory=list)
    review_notes: Optional[str] = None
