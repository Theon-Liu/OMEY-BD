"""CLI entry point: python -m competition_langgraph <input_file>"""

import sys
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m competition_langgraph <input_file>")
        print("  input_file: path to seller materials (txt/md)")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if not input_path.exists():
        print(f"Error: file not found: {input_path}")
        sys.exit(1)

    raw_input = input_path.read_text(encoding="utf-8")
    print(f"[*] Loaded input: {input_path} ({len(raw_input)} chars)")

    from .graph import build_graph

    graph = build_graph()
    initial_state = {"raw_input": raw_input}

    print("[*] Running pipeline...")
    result = graph.invoke(initial_state)

    report = result.get("report", "")
    if not report:
        print("[!] No report generated")
        sys.exit(1)

    # Write report to output file
    stem = input_path.stem
    out_path = input_path.parent / f"{stem}_report.md"
    out_path.write_text(report, encoding="utf-8")
    print(f"[*] Report written to: {out_path}")

    # Print summary stats
    print(f"[*] Trials found: {len(result.get('trial_results', []))}")
    print(f"[*] PubMed articles: {len(result.get('pubmed_results', []))}")
    print(f"[*] Red flags: {len(result.get('red_flags', []))}")
    print(f"[*] Discrepancies: {len(result.get('discrepancies', []))}")
    print(f"[*] Retries: {result.get('retry_count', 0)}")


if __name__ == "__main__":
    main()
