"""Node: search PubMed based on research plan"""

from ..tools.adapters import search_pubmed
from ..state import PipelineState


def search_pubmed_node(state: PipelineState) -> dict:
    """Execute PubMed searches from research plan."""
    plan = state.get("research_plan", [])
    all_results = []

    for query_line in plan:
        if not query_line.lower().startswith("pubmed"):
            continue
        query = query_line.split(":", 1)[-1].strip()
        results = search_pubmed(
            query=query,
            publication_types=["Clinical Trial", "Randomized Controlled Trial"],
            date_range="2015:2026",
            limit=30,
        )
        valid = [r for r in results if "error" not in r]
        all_results.extend(valid)

    # Deduplicate by pmid
    seen = set()
    deduped = []
    for r in all_results:
        pmid = r.get("pmid", "")
        if pmid and pmid not in seen:
            seen.add(pmid)
            deduped.append(r)

    return {"pubmed_results": deduped}
