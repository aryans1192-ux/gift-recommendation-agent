from typing import List, Optional
from pydantic import BaseModel, Field


class ProductCandidate(BaseModel):
    name: str
    url: str
    store: Optional[str] = None
    price_raw: Optional[str] = None
    price_value: Optional[float] = None
    currency: Optional[str] = None
    snippet: Optional[str] = None
    source_query: Optional[str] = None


class ValidatedProduct(BaseModel):
    product: ProductCandidate
    relevance_score: float = 0.0
    budget_fit: bool = False
    professionalism_score: float = 0.0
    availability_signal: Optional[str] = None
    appropriateness_notes: Optional[str] = None
    country_fit: bool = False
    final_score: float = 0.0
    reasons: List[str] = Field(default_factory=list)
    risk_level: str = "low"
    assumptions: List[str] = Field(default_factory=list)
