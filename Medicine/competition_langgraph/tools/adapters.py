"""Adapters for existing mcp_server/tools - adds proxy support and PubMed XML parsing"""
from __future__ import annotations

import xml.etree.ElementTree as ET
import requests
from typing import Any

from ..config import get_proxy

# --- ClinicalTrials.gov adapter ---

CT_BASE_URL = "https://clinicaltrials.gov/api/v2/studies"


def search_clinical_trials(
    query: str,
    phase: list[str] | None = None,
    status: list[str] | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    params = {
        "query.term": query,
        "pageSize": min(limit, 100),
        "format": "json",
    }
    if phase:
        params["filter.phase"] = ",".join(phase)
    if status:
        params["filter.overallStatus"] = ",".join(status)

    proxy = get_proxy()
    try:
        resp = requests.get(CT_BASE_URL, params=params,
                            proxies=proxy, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        trials = []
        for study in data.get("studies", []):
            proto = study.get("protocolSection", {})
            trials.append(_extract_trial(proto))
        return trials
    except requests.RequestException as e:
        return [{"error": str(e)}]


def _extract_trial(protocol: dict) -> dict[str, Any]:
    id_mod = protocol.get("identificationModule", {})
    status_mod = protocol.get("statusModule", {})
    sponsor_mod = protocol.get("sponsorCollaboratorsModule", {})
    design_mod = protocol.get("designModule", {})
    cond_mod = protocol.get("conditionsModule", {})
    arms_mod = protocol.get("armsInterventionsModule", {})

    interventions = []
    for iv in arms_mod.get("interventions", []):
        interventions.append(iv.get("name", ""))

    phases = design_mod.get("phases", [])
    return {
        "nct_id": id_mod.get("nctId", ""),
        "title": id_mod.get("briefTitle", ""),
        "status": status_mod.get("overallStatus", ""),
        "phase": phases[0] if phases else "Unknown",
        "sponsor": sponsor_mod.get("leadSponsor", {}).get("name", ""),
        "conditions": cond_mod.get("conditions", []),
        "interventions": interventions,
        "enrollment": design_mod.get("enrollmentInfo", {}).get("count", 0),
        "start_date": status_mod.get("startDateStruct", {}).get("date", ""),
        "completion_date": status_mod.get("completionDateStruct", {}).get("date", ""),
    }


# --- PubMed adapter (with full XML parsing) ---

PM_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
PM_SEARCH = f"{PM_BASE}/esearch.fcgi"
PM_FETCH = f"{PM_BASE}/efetch.fcgi"


def search_pubmed(
    query: str,
    publication_types: list[str] | None = None,
    date_range: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    full_query = query
    if publication_types:
        pt = " OR ".join([f'"{t}"[pt]' for t in publication_types])
        full_query = f"({query}) AND ({pt})"
    if date_range:
        full_query = f"({full_query}) AND ({date_range}[dp])"

    proxy = get_proxy()
    try:
        resp = requests.get(PM_SEARCH, params={
            "db": "pubmed", "term": full_query,
            "retmax": limit, "retmode": "json",
        }, proxies=proxy, timeout=30)
        resp.raise_for_status()
        pmids = resp.json().get("esearchresult", {}).get("idlist", [])
        if not pmids:
            return []
        return _fetch_pubmed_details(pmids, proxy)
    except requests.RequestException as e:
        return [{"error": str(e)}]


def _fetch_pubmed_details(
    pmids: list[str], proxy: dict | None
) -> list[dict[str, Any]]:
    """Fetch and parse PubMed article details from XML."""
    try:
        resp = requests.get(PM_FETCH, params={
            "db": "pubmed", "id": ",".join(pmids), "retmode": "xml",
        }, proxies=proxy, timeout=30)
        resp.raise_for_status()
        return _parse_pubmed_xml(resp.text)
    except requests.RequestException as e:
        return [{"error": str(e)}]


def _parse_pubmed_xml(xml_text: str) -> list[dict[str, Any]]:
    """Parse PubMed efetch XML into structured dicts."""
    root = ET.fromstring(xml_text)
    articles = []
    for article_el in root.findall(".//PubmedArticle"):
        citation_el = article_el.find("MedlineCitation")
        citation = citation_el if citation_el is not None else article_el
        art = citation.find("Article")
        if art is None:
            continue

        pmid_el = citation.find("PMID")
        pmid = pmid_el.text if pmid_el is not None else ""

        title_el = art.find("ArticleTitle")
        title = title_el.text or "" if title_el is not None else ""

        # Abstract
        abstract_parts = []
        abs_el = art.find("Abstract")
        if abs_el is not None:
            for at in abs_el.findall("AbstractText"):
                label = at.get("Label", "")
                text = "".join(at.itertext())
                if label:
                    abstract_parts.append(f"{label}: {text}")
                else:
                    abstract_parts.append(text)

        # Journal
        journal_el = art.find("Journal/Title")
        journal = journal_el.text if journal_el is not None else ""

        # Year
        year = ""
        date_el = art.find("Journal/JournalIssue/PubDate/Year")
        if date_el is not None:
            year = date_el.text or ""

        # Authors
        authors = []
        for au in art.findall("AuthorList/Author"):
            last = au.findtext("LastName", "")
            fore = au.findtext("ForeName", "")
            if last:
                authors.append(f"{last} {fore}".strip())

        articles.append({
            "pmid": pmid,
            "title": title,
            "abstract": "\n".join(abstract_parts),
            "journal": journal,
            "year": year,
            "authors": authors[:5],  # first 5 authors
        })
    return articles
