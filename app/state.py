from typing import TypedDict, List, Dict, Any, Optional


class GiftRecommendationState(TypedDict, total=False):
    # Input
    contact: Dict[str, Any]

    # Profile Analysis
    profile_summary: str

    # Signals
    strong_signals: List[str]
    weak_signals: List[str]

    # Guardrails
    safe_signals: List[str]
    removed_signals: List[Dict[str, str]]

    # Search
    search_queries: List[str]

    # Products
    products_found: List[Dict]
    validated_products: List[Dict]

    # Ranking
    ranked_products: List[Dict]

    # Critic
    critic_result: Dict

    # Personalized Notes
    personalized_messages: List[Dict]

    # Human Review
    review_status: str
    available_actions: List[str]

    # Workflow control
    regen_attempts: int
    review_comment: Optional[str]

    # Final output
    final_bundle: Dict[str, Any]
