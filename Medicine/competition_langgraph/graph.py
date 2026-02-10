"""Graph construction - assemble nodes with conditional edges and parallel search"""
from __future__ import annotations

from langgraph.graph import StateGraph, END
from langgraph.types import Send

from .state import PipelineState
from .nodes.parse_input import parse_input
from .nodes.plan_research import plan_research
from .nodes.search_trials import search_trials
from .nodes.search_pubmed import search_pubmed_node
from .nodes.cross_validate import cross_validate
from .nodes.quality_check import quality_check, route_after_quality
from .nodes.generate_report import generate_report


def route_to_search(state: PipelineState) -> list[Send]:
    """Fan-out to parallel search nodes via Send API."""
    return [
        Send("search_trials", state),
        Send("search_pubmed", state),
    ]


def build_graph() -> StateGraph:
    """Build and compile the pipeline evaluation graph."""
    graph = StateGraph(PipelineState)

    # Add nodes
    graph.add_node("parse_input", parse_input)
    graph.add_node("plan_research", plan_research)
    graph.add_node("search_trials", search_trials)
    graph.add_node("search_pubmed", search_pubmed_node)
    graph.add_node("cross_validate", cross_validate)
    graph.add_node("quality_check", quality_check)
    graph.add_node("generate_report", generate_report)

    # Edges
    graph.set_entry_point("parse_input")
    graph.add_edge("parse_input", "plan_research")

    # Parallel search via conditional edges + Send
    graph.add_conditional_edges("plan_research", route_to_search)

    # Both search nodes feed into cross_validate
    graph.add_edge("search_trials", "cross_validate")
    graph.add_edge("search_pubmed", "cross_validate")

    # Cross-validate → quality check
    graph.add_edge("cross_validate", "quality_check")

    # Quality gate: retry or report
    graph.add_conditional_edges(
        "quality_check",
        route_after_quality,
        {"retry": "plan_research", "report": "generate_report"},
    )

    graph.add_edge("generate_report", END)

    return graph.compile()
