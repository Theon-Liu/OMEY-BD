# PubMed Search Tool
# PubMed 文献检索工具

"""
PubMed E-utilities API 搜索工具
支持按关键词、MeSH 术语、发表类型等条件搜索文献
"""

import requests
from typing import Any


BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
SEARCH_URL = f"{BASE_URL}/esearch.fcgi"
FETCH_URL = f"{BASE_URL}/efetch.fcgi"


def search_pubmed(
    query: str,
    publication_types: list[str] | None = None,
    date_range: str | None = None,
    limit: int = 50
) -> list[dict[str, Any]]:
    """
    Search PubMed for publications

    Args:
        query: Search query string
        publication_types: Filter by publication type
        date_range: Date range filter (e.g., "2020:2026")
        limit: Maximum results to return

    Returns:
        List of publication records
    """
    # Build query with filters
    full_query = query
    if publication_types:
        pt_filter = " OR ".join([f'"{pt}"[pt]' for pt in publication_types])
        full_query = f"({query}) AND ({pt_filter})"

    if date_range:
        full_query = f"({full_query}) AND ({date_range}[dp])"

    # Search for PMIDs
    search_params = {
        "db": "pubmed",
        "term": full_query,
        "retmax": limit,
        "retmode": "json"
    }

    try:
        response = requests.get(SEARCH_URL, params=search_params, timeout=30)
        response.raise_for_status()
        data = response.json()

        pmids = data.get("esearchresult", {}).get("idlist", [])
        if not pmids:
            return []

        # Fetch details for PMIDs
        return fetch_details(pmids)

    except requests.RequestException as e:
        return [{"error": str(e)}]


def fetch_details(pmids: list[str]) -> list[dict[str, Any]]:
    """Fetch publication details for given PMIDs"""
    fetch_params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml"
    }

    try:
        response = requests.get(FETCH_URL, params=fetch_params, timeout=30)
        response.raise_for_status()
        # XML parsing would go here
        # For now, return PMIDs as placeholder
        return [{"pmid": pmid} for pmid in pmids]

    except requests.RequestException as e:
        return [{"error": str(e)}]
