"""Node: cross-validate seller claims against public data"""

import json
from pathlib import Path
import yaml
from langchain_core.messages import HumanMessage

from ..config import get_llm
from ..prompts.templates import CROSS_VALIDATE
from ..state import PipelineState

# Path to evidence rules YAML
RULES_PATH = (
    Path(__file__).parent.parent.parent
    / "knowledge_vault" / "rules" / "clinical_evidence_rules.yaml"
)


def cross_validate(state: PipelineState) -> dict:
    """Compare seller claims vs public data, flag discrepancies."""
    llm = get_llm()

    # Load evidence rules
    rules_text = ""
    if RULES_PATH.exists():
        with open(RULES_PATH, encoding="utf-8") as f:
            rules_text = f.read()

    prompt = CROSS_VALIDATE.format(
        seller_claims=json.dumps(
            state.get("seller_claims", {}), ensure_ascii=False, indent=2
        ),
        trial_results=json.dumps(
            state.get("trial_results", [])[:20], ensure_ascii=False, indent=2
        ),
        pubmed_results=json.dumps(
            state.get("pubmed_results", [])[:20], ensure_ascii=False, indent=2
        ),
        evidence_rules=rules_text,
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    text = response.content
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    parsed = json.loads(text.strip())
    return {
        "discrepancies": parsed.get("discrepancies", []),
        "red_flags": parsed.get("red_flags", []),
        "missing_info": parsed.get("missing_info", []),
        "evidence_summary": parsed.get("evidence_summary", {}),
    }
