"""FastAPI server exposing the gift recommendation workflow.

Run with:
    uvicorn app.main:app --reload
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.graph import run_workflow
from app.models.contact import Contact
from app.models.review import ReviewAction
from app.nodes.human_review import apply_review_action
from app.state import GiftRecommendationState
from app.utils.logger import get_logger

log = get_logger(__name__)

app = FastAPI(
    title="Hyper-Personalised Gift Recommendation Agent",
    version="0.1.0",
    description=(
        "Multi-step LangGraph workflow that recommends the top 3 personalised "
        "gifts for a contact based on LinkedIn-style profile data."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class RecommendRequest(BaseModel):
    contacts: List[Contact] = Field(..., description="One or more contacts")


class RecommendResponse(BaseModel):
    bundles: List[Dict[str, Any]]


class ReviewRequest(BaseModel):
    state: GiftRecommendationState
    action: ReviewAction


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    bundles: List[Dict[str, Any]] = []
    for contact in req.contacts:
        try:
            bundle = run_workflow(contact.model_dump())
        except Exception as exc:
            log.error("recommend: workflow failed for %s (%s)", contact.name, exc)
            raise HTTPException(status_code=500, detail=str(exc)) from exc
        bundles.append(bundle)
    return RecommendResponse(bundles=bundles)


@app.post("/review")
def review(req: ReviewRequest):
    """Apply a human review action to a previously computed bundle."""
    state = dict(req.state)
    state.update(apply_review_action(state, req.action.action))
    return state
