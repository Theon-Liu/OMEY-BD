"""Node: generate final IC evaluation report"""

import json
from pathlib import Path
from langchain_core.messages import HumanMessage

from ..config import get_llm
from ..prompts.templates import GENERATE_REPORT
from ..state import PipelineState

TEMPLATE_PATH = (
    Path(__file__).parent.parent.parent
    / "knowledge_vault" / "templates" / "ic_memo_template.md"
)


def generate_report(state: PipelineState) -> dict:
    """Generate Markdown evaluation report."""
    llm = get_llm()

    template_text = ""
    if TEMPLATE_PATH.exists():
        with open(TEMPLATE_PATH, encoding="utf-8") as f:
            template_text = f.read()

    indications_str = json.dumps(
        state.get("indications", []), ensure_ascii=False
    )
    prompt = GENERATE_REPORT.format(
        asset_name=state.get("asset_name", ""),
        target=state.get("target", ""),
        mechanism=state.get("mechanism", ""),
        indications=indications_str,
        seller_claims=json.dumps(
            state.get("seller_claims", {}), ensure_ascii=False, indent=2
        ),
        evidence_summary=json.dumps(
            state.get("evidence_summary", {}), ensure_ascii=False, indent=2
        ),
        discrepancies=json.dumps(
            state.get("discrepancies", []), ensure_ascii=False, indent=2
        ),
        red_flags=json.dumps(
            state.get("red_flags", []), ensure_ascii=False
        ),
        missing_info=json.dumps(
            state.get("missing_info", []), ensure_ascii=False
        ),
        report_template=template_text,
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    return {"report": response.content}
