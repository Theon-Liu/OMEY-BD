"""Node: parse seller materials into structured pipeline info"""

import json
from langchain_core.messages import HumanMessage

from ..config import get_llm
from ..prompts.templates import PARSE_INPUT
from ..state import PipelineState


def parse_input(state: PipelineState) -> dict:
    """Parse raw seller materials into structured fields."""
    llm = get_llm()
    prompt = PARSE_INPUT.format(raw_input=state["raw_input"])
    response = llm.invoke([HumanMessage(content=prompt)])

    # Extract JSON from response
    text = response.content
    # Handle markdown code blocks
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    parsed = json.loads(text.strip())

    return {
        "asset_name": parsed.get("asset_name", ""),
        "target": parsed.get("target", ""),
        "mechanism": parsed.get("mechanism", ""),
        "indications": parsed.get("indications", []),
        "dosing": parsed.get("dosing", {}),
        "seller_claims": parsed.get("seller_claims", {}),
        "retry_count": 0,
        "trial_results": [],
        "pubmed_results": [],
    }
