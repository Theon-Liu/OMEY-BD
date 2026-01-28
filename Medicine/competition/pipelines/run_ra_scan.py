# RA Competition Scan Pipeline
# 类风湿关节炎竞争格局扫描流水线

"""
执行 RA JAK 抑制剂竞争格局扫描的完整流水线
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp_server.tools import search_trials, search_pubmed


def run_ra_scan(output_dir: str = "data/raw") -> dict:
    """
    Run RA JAK inhibitor competition scan

    Args:
        output_dir: Directory to save raw data

    Returns:
        Summary of scan results
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    results = {
        "timestamp": timestamp,
        "indication": "Rheumatoid Arthritis",
        "mechanism": "JAK inhibitors"
    }

    # Step 1: Search ClinicalTrials.gov
    print("Searching ClinicalTrials.gov...")
    query = "(Rheumatoid Arthritis) AND (JAK inhibitor)"
    trials = search_trials(
        query=query,
        phase=["PHASE2", "PHASE3"],
        status=["RECRUITING", "ACTIVE_NOT_RECRUITING", "COMPLETED"],
        limit=100
    )

    trials_file = output_path / f"trials_{timestamp}.json"
    with open(trials_file, "w", encoding="utf-8") as f:
        json.dump(trials, f, ensure_ascii=False, indent=2)

    results["trials_count"] = len(trials)
    results["trials_file"] = str(trials_file)
    print(f"Found {len(trials)} trials")

    # Step 2: Search PubMed
    print("Searching PubMed...")
    pubmed_query = '"rheumatoid arthritis" AND "JAK inhibitor"'
    publications = search_pubmed(
        query=pubmed_query,
        publication_types=["Clinical Trial", "Randomized Controlled Trial"],
        date_range="2020:2026",
        limit=50
    )

    pubs_file = output_path / f"publications_{timestamp}.json"
    with open(pubs_file, "w", encoding="utf-8") as f:
        json.dump(publications, f, ensure_ascii=False, indent=2)

    results["publications_count"] = len(publications)
    results["publications_file"] = str(pubs_file)
    print(f"Found {len(publications)} publications")

    # Save summary
    summary_file = output_path / f"scan_summary_{timestamp}.json"
    with open(summary_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nScan complete. Summary saved to {summary_file}")
    return results


if __name__ == "__main__":
    run_ra_scan()
