"""Node: quality gate - decide retry or proceed to report"""

import json
from langchain_core.messages import HumanMessage

from ..config import get_llm
from ..prompts.templates import QUALITY_CHECK
from ..state import PipelineState


def quality_check(state: PipelineState) -> dict:
    """Check info completeness, return decision for routing."""
    llm = get_llm()
    missing = state.get("missing_info", [])

    prompt = QUALITY_CHECK.format(
        n_trials=len(state.get("trial_results", [])),
        n_pubmed=len(state.get("pubmed_results", [])),
        n_discrepancies=len(state.get("discrepancies", [])),
        n_red_flags=len(state.get("red_flags", [])),
        missing_info="\n".join(f"- {m}" for m in missing) if missing else "无",
        retry_count=state.get("retry_count", 0),
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    text = response.content
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    parsed = json.loads(text.strip())
    decision = parsed.get("decision", "report")

    # Force report if retry limit reached
    retry_count = state.get("retry_count", 0)
    if decision == "retry" and retry_count >= 3:
        decision = "report"

    updates: dict = {"_decision": decision}
    if decision == "retry":
        updates["retry_count"] = retry_count + 1
    return updates


def route_after_quality(state: PipelineState) -> str:
    """Conditional edge: route based on quality_check decision."""
    return state.get("_decision", "report")
