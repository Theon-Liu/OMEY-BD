# ClinicalTrials.gov Search Tool
# 临床试验搜索工具

"""
ClinicalTrials.gov API 搜索工具
支持按适应症、机制、阶段等条件搜索临床试验
"""

import requests
from typing import Any
from dataclasses import dataclass


@dataclass
class TrialResult:
    """Clinical trial search result"""
    nct_id: str
    title: str
    status: str
    phase: str
    sponsor: str
    conditions: list[str]
    interventions: list[str]
    enrollment: int
    start_date: str
    completion_date: str


BASE_URL = "https://clinicaltrials.gov/api/v2/studies"


def search_trials(
    query: str,
    phase: list[str] | None = None,
    status: list[str] | None = None,
    limit: int = 100
) -> list[dict[str, Any]]:
    """
    Search ClinicalTrials.gov for trials

    Args:
        query: Search query string
        phase: Phase filter (e.g., ["PHASE2", "PHASE3"])
        status: Status filter (e.g., ["RECRUITING", "COMPLETED"])
        limit: Maximum results to return

    Returns:
        List of trial records
    """
    params = {
        "query.term": query,
        "pageSize": min(limit, 100),
        "format": "json"
    }

    if phase:
        params["filter.phase"] = ",".join(phase)

    if status:
        params["filter.overallStatus"] = ",".join(status)

    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        trials = []
        for study in data.get("studies", []):
            protocol = study.get("protocolSection", {})
            trials.append(extract_trial_info(protocol))

        return trials

    except requests.RequestException as e:
        return [{"error": str(e)}]


def extract_trial_info(protocol: dict) -> dict[str, Any]:
    """Extract relevant info from protocol section"""
    id_module = protocol.get("identificationModule", {})
    status_module = protocol.get("statusModule", {})
    sponsor_module = protocol.get("sponsorCollaboratorsModule", {})
    design_module = protocol.get("designModule", {})
    conditions_module = protocol.get("conditionsModule", {})

    return {
        "nct_id": id_module.get("nctId", ""),
        "title": id_module.get("briefTitle", ""),
        "status": status_module.get("overallStatus", ""),
        "phase": design_module.get("phases", ["Unknown"])[0] if design_module.get("phases") else "Unknown",
        "sponsor": sponsor_module.get("leadSponsor", {}).get("name", ""),
        "conditions": conditions_module.get("conditions", []),
        "enrollment": design_module.get("enrollmentInfo", {}).get("count", 0)
    }
