from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from app.models.product import ProductCandidate


class ProfileSignals(BaseModel):
    strong_signals: List[str] = Field(default_factory=list)
    weak_signals: List[str] = Field(default_factory=list)
    signals_to_avoid: List[str] = Field(default_factory=list)
    safe_signals: List[str] = Field(default_factory=list)
    removed_signals: List[Dict[str, str]] = Field(default_factory=list)


class SearchTrace(BaseModel):
    queries_used: List[str] = Field(default_factory=list)
    products_considered_count: int = 0


class GiftRecommendation(BaseModel):
    rank: int
    gift_name: str
    product_url: str
    store: Optional[str] = None
    estimated_price: Optional[str] = None
    why_this_gift: str
    personalisation_reasoning: List[str] = Field(default_factory=list)
    personalised_message: str
    confidence_score: float = 0.0
    risk_level: str = "low"
    assumptions: List[str] = Field(default_factory=list)
    evidence: List[str] = Field(default_factory=list)


class HumanReview(BaseModel):
    status: str = "pending_review"
    available_actions: List[str] = Field(
        default_factory=lambda: ["approve", "reject", "edit", "regenerate"]
    )


class RecommendationBundle(BaseModel):
    contact_name: str
    profile_signals: ProfileSignals
    search_trace: SearchTrace
    recommended_gifts: List[GiftRecommendation]
    human_review: HumanReview = Field(default_factory=HumanReview)
    profile_summary: Optional[str] = None
    notes: Optional[str] = None
