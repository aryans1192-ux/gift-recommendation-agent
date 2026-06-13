from typing import List, Optional
from pydantic import BaseModel, Field


class Experience(BaseModel):
    title: str
    company: str
    description: Optional[str] = None


class LinkedInProfile(BaseModel):
    headline: Optional[str] = None
    about: Optional[str] = None
    experience: List[Experience] = Field(default_factory=list)
    recent_posts: List[str] = Field(default_factory=list)
    recent_comments: List[str] = Field(default_factory=list)
    engaged_topics: List[str] = Field(default_factory=list)


class RelationshipContext(BaseModel):
    relationship_type: Optional[str] = None
    last_interaction: Optional[str] = None
    business_goal: Optional[str] = None


class GiftContext(BaseModel):
    occasion: Optional[str] = None
    budget_min: float = 0
    budget_max: float = 0
    currency: str = "USD"
    country: str = "USA"


class Contact(BaseModel):
    name: str
    role: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    linkedin_profile: LinkedInProfile = Field(default_factory=LinkedInProfile)
    relationship_context: RelationshipContext = Field(default_factory=RelationshipContext)
    gift_context: GiftContext = Field(default_factory=GiftContext)
