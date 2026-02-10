"""Node: search ClinicalTrials.gov based on research plan"""

from ..tools.adapters import search_clinical_trials
from ..state import PipelineState


def search_trials(state: PipelineState) -> dict:
    """Execute ClinicalTrials.gov searches from research plan."""
    plan = state.get("research_plan", [])
    all_results = []

    for query_line in plan:
        if not query_line.lower().startswith("clinicaltrials"):
            continue
        # Extract search term after "ClinicalTrials: "
        query = query_line.split(":", 1)[-1].strip()
        results = search_clinical_trials(
            query=query,
            phase=["PHASE2", "PHASE3"],
            limit=50,
        )
        # Filter out error entries for counting
        valid = [r for r in results if "error" not in r]
        all_results.extend(valid)

    # Deduplicate by nct_id
    seen = set()
    deduped = []
    for r in all_results:
        nct = r.get("nct_id", "")
        if nct and nct not in seen:
            seen.add(nct)
            deduped.append(r)

    return {"trial_results": deduped}
