# Test ClinicalTrials Search Tool
# 临床试验搜索工具测试

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp_server.tools.clinicaltrials_search import search_trials, extract_trial_info


class TestClinicalTrialsSearch:
    """Tests for ClinicalTrials.gov search tool"""

    def test_search_returns_list(self):
        """Search should return a list"""
        result = search_trials("rheumatoid arthritis", limit=5)
        assert isinstance(result, list)

    def test_search_with_phase_filter(self):
        """Search with phase filter should work"""
        result = search_trials(
            "rheumatoid arthritis",
            phase=["PHASE3"],
            limit=5
        )
        assert isinstance(result, list)

    def test_extract_trial_info(self):
        """Extract trial info should handle empty protocol"""
        protocol = {}
        result = extract_trial_info(protocol)
        assert result["nct_id"] == ""
        assert result["title"] == ""

    def test_extract_trial_info_with_data(self):
        """Extract trial info should extract correct fields"""
        protocol = {
            "identificationModule": {
                "nctId": "NCT12345678",
                "briefTitle": "Test Trial"
            },
            "statusModule": {
                "overallStatus": "RECRUITING"
            }
        }
        result = extract_trial_info(protocol)
        assert result["nct_id"] == "NCT12345678"
        assert result["title"] == "Test Trial"
        assert result["status"] == "RECRUITING"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
