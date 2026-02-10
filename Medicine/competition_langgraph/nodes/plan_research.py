"""Node: plan research strategy based on parsed pipeline info"""

import json
from langchain_core.messages import HumanMessage

from ..config import get_llm
from ..prompts.templates import PLAN_RESEARCH
from ..state import PipelineState


def plan_research(state: PipelineState) -> dict:
    """Decide search strategy based on indication/target type."""
    llm = get_llm()

    indications_str = json.dumps(state.get("indications", []), ensure_ascii=False)
    missing = state.get("missing_info", [])
    missing_str = "\n".join(f"- {m}" for m in missing) if missing else "（首次搜索，无缺失信息）"

    prompt = PLAN_RESEARCH.format(
        asset_name=state.get("asset_name", ""),
        target=state.get("target", ""),
        mechanism=state.get("mechanism", ""),
        indications=indications_str,
        n_trials=len(state.get("trial_results", [])),
        n_pubmed=len(state.get("pubmed_results", [])),
        missing_info=missing_str,
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    text = response.content
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    parsed = json.loads(text.strip())
    return {"research_plan": parsed.get("research_plan", [])}
