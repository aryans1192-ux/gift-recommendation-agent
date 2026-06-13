"""LangGraph assembly for the gift recommendation workflow.

Nodes (in order):
    profile_analyzer   - summarise the contact
    signal_extractor   - pull strong/weak gifting signals
    guardrail_filter   - drop sensitive signals
    qurey_generator    - build web search queries
    product_search     - run queries against Tavily / DuckDuckGo
    product_validator  - rule + budget + country checks
    ranking_engine     - LLM pick of top 3 with reasoning
    message_generator  - personalised note per gift
    critic_agent       - quality review of the bundle
    human_review       - pause for human approval
    assemble_output    - convert state to the assignment output schema

The graph uses an iterative loop: if the critic says we should regenerate
signals or queries we loop back to that step (up to 2 retries) so the
workflow degrades gracefully when the first pass is weak.
"""

from __future__ import annotations

from typing import Any, Dict, Literal

from langgraph.graph import END, StateGraph

from app.nodes.assemble_output import assemble_output
from app.nodes.critic_agent import critic_agent
from app.nodes.guardrail_filter import guardrail_filter
from app.nodes.human_review import human_review
from app.nodes.message_generator import message_generator
from app.nodes.product_search import product_search
from app.nodes.product_validator import product_validator
from app.nodes.profile_analyzer import profile_analyzer
from app.nodes.qurey_generator import qurey_generator
from app.nodes.ranking_engine import ranking_engine
from app.nodes.signal_extractor import signal_extractor
from app.state import GiftRecommendationState
from app.utils.logger import get_logger

log = get_logger(__name__)

MAX_REGEN_ATTEMPTS = 2


def _route_after_critic(state: Dict[str, Any]) -> Literal[
    "qurey_generator", "signal_extractor", "human_review"
]:
    critic = state.get("critic_result") or {}
    attempts = int(state.get("regen_attempts", 0) or 0)

    if critic.get("regenerate_signals") and attempts < MAX_REGEN_ATTEMPTS:
        log.info("routing: critic requested signal regeneration (attempt %d)", attempts + 1)
        return "signal_extractor"
    if critic.get("regenerate_queries") and attempts < MAX_REGEN_ATTEMPTS:
        log.info("routing: critic requested query regeneration (attempt %d)", attempts + 1)
        return "qurey_generator"
    return "human_review"


def build_graph():
    workflow = StateGraph(GiftRecommendationState)

    workflow.add_node("profile_analyzer", profile_analyzer)
    workflow.add_node("signal_extractor", signal_extractor)
    workflow.add_node("guardrail_filter", guardrail_filter)
    workflow.add_node("qurey_generator", qurey_generator)
    workflow.add_node("product_search", product_search)
    workflow.add_node("product_validator", product_validator)
    workflow.add_node("ranking_engine", ranking_engine)
    workflow.add_node("message_generator", message_generator)
    workflow.add_node("critic_agent", critic_agent)
    workflow.add_node("human_review", human_review)
    workflow.add_node("assemble_output", assemble_output)

    workflow.set_entry_point("profile_analyzer")

    workflow.add_edge("profile_analyzer", "signal_extractor")
    workflow.add_edge("signal_extractor", "guardrail_filter")
    workflow.add_edge("guardrail_filter", "qurey_generator")
    workflow.add_edge("qurey_generator", "product_search")
    workflow.add_edge("product_search", "product_validator")
    workflow.add_edge("product_validator", "ranking_engine")
    workflow.add_edge("ranking_engine", "message_generator")
    workflow.add_edge("message_generator", "critic_agent")

    workflow.add_conditional_edges(
        "critic_agent",
        _route_after_critic,
        {
            "signal_extractor": "signal_extractor",
            "qurey_generator": "qurey_generator",
            "human_review": "human_review",
        },
    )

    workflow.add_edge("human_review", "assemble_output")
    workflow.add_edge("assemble_output", END)

    return workflow.compile()


_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


def run_workflow(contact: Dict[str, Any]) -> Dict[str, Any]:
    """Run the full workflow for a single contact and return the final bundle."""
    graph = get_graph()
    initial_state: GiftRecommendationState = {
        "contact": contact,
        "profile_summary": "",
        "strong_signals": [],
        "weak_signals": [],
        "safe_signals": [],
        "removed_signals": [],
        "search_queries": [],
        "products_found": [],
        "validated_products": [],
        "ranked_products": [],
        "critic_result": {},
        "personalized_messages": [],
        "review_status": "pending_review",
        "regen_attempts": 0,
    }
    log.info("run_workflow: starting workflow for %s", contact.get("name"))
    final_state = graph.invoke(initial_state)
    return final_state.get("final_bundle", {})
