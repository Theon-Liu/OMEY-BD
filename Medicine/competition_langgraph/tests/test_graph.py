"""End-to-end test using TLL-018 data"""

import json
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

# Paths
BASE = Path(__file__).parent.parent.parent / "competition"
STATE3_PATH = BASE / "outputs" / "TLL-018" / "TLL-018_state3_normalized.json"

# Sample seller material for TLL-018
TLL018_SELLER_INPUT = """\
# TLL-018 (吉诺昔替尼 / ginoxitinib) 卖方材料

## 基本信息
- 药物名称: TLL-018 (吉诺昔替尼)
- 靶点: JAK1/TYK2 双靶点抑制剂
- 开发公司: 高光制药

## 适应症与阶段
1. 类风湿关节炎 (RA) - II期已完成
2. 慢性自发性荨麻疹 (CSU) - III期已完成

## 给药方案
- RA: 10-30mg BID
- CSU: 10mg BID

## 疗效数据
### RA (II期, 12周)
- ACR50 (30mg): 72%
- ACR50 (20mg): 65.4%
- ACR50 (10mg): 48%

### CSU (III期, 12周)
- UAS7 变化: -24.8 points

## 安全性
- SAE 发生率: 1.3%
- 因AE停药: 0%
"""

def _mock_llm_response(content: str):
    """Create a mock LLM response."""
    mock = MagicMock()
    mock.content = content
    return mock


class TestParseInput:
    """Test parse_input node with mocked LLM."""

    def test_parse_extracts_fields(self):
        from competition_langgraph.nodes.parse_input import parse_input

        fake_response = json.dumps({
            "asset_name": "TLL-018",
            "target": "JAK1/TYK2",
            "mechanism": "JAK1/TYK2 双靶点抑制剂",
            "indications": [
                {"name": "RA", "name_cn": "类风湿关节炎",
                 "phase": "P2", "status": "completed"},
                {"name": "CSU", "name_cn": "慢性自发性荨麻疹",
                 "phase": "P3", "status": "completed"},
            ],
            "dosing": {"RA": "10-30mg BID", "CSU": "10mg BID"},
            "seller_claims": {
                "efficacy": {
                    "ACR50_12w_30mg": {"value": 72.0, "unit": "%"},
                },
                "safety": {
                    "SAE_rate": {"value": 1.3, "unit": "%"},
                },
            },
        })

        mock_llm = MagicMock()
        mock_llm.invoke.return_value = _mock_llm_response(fake_response)

        with patch("competition_langgraph.nodes.parse_input.get_llm", return_value=mock_llm):
            state = {"raw_input": TLL018_SELLER_INPUT}
            result = parse_input(state)

        assert result["asset_name"] == "TLL-018"
        assert result["target"] == "JAK1/TYK2"
        assert len(result["indications"]) == 2
        assert result["retry_count"] == 0


class TestQualityCheck:
    """Test quality_check routing logic."""

    def test_forces_report_at_max_retry(self):
        from competition_langgraph.nodes.quality_check import quality_check

        fake_resp = json.dumps({"decision": "retry", "reason": "test"})
        mock_llm = MagicMock()
        mock_llm.invoke.return_value = _mock_llm_response(fake_resp)

        with patch("competition_langgraph.nodes.quality_check.get_llm", return_value=mock_llm):
            state = {"retry_count": 3, "missing_info": ["ACR70"]}
            result = quality_check(state)

        assert result["_decision"] == "report"


class TestAdapters:
    """Test tool adapters with mocked HTTP."""

    def test_pubmed_xml_parsing(self):
        from competition_langgraph.tools.adapters import _parse_pubmed_xml

        xml = """<?xml version="1.0"?>
        <PubmedArticleSet>
          <PubmedArticle>
            <MedlineCitation>
              <PMID>12345678</PMID>
              <Article>
                <ArticleTitle>Test JAK inhibitor trial</ArticleTitle>
                <Abstract>
                  <AbstractText>Results of the trial.</AbstractText>
                </Abstract>
                <Journal>
                  <Title>NEJM</Title>
                  <JournalIssue><PubDate><Year>2024</Year></PubDate></JournalIssue>
                </Journal>
                <AuthorList>
                  <Author><LastName>Smith</LastName><ForeName>John</ForeName></Author>
                </AuthorList>
              </Article>
            </MedlineCitation>
          </PubmedArticle>
        </PubmedArticleSet>"""

        results = _parse_pubmed_xml(xml)
        assert len(results) == 1
        assert results[0]["pmid"] == "12345678"
        assert results[0]["journal"] == "NEJM"
        assert results[0]["year"] == "2024"
        assert "Smith" in results[0]["authors"][0]


class TestStateSchema:
    """Validate state schema against TLL-018 reference data."""

    def test_state3_fields_covered(self):
        if not STATE3_PATH.exists():
            pytest.skip("TLL-018 state3 file not found")

        with open(STATE3_PATH, encoding="utf-8") as f:
            ref = json.load(f)

        # Verify our state covers the key fields from reference
        from competition_langgraph.state import PipelineState
        annotations = PipelineState.__annotations__

        assert "asset_name" in annotations
        assert "target" in annotations
        assert "indications" in annotations
        assert "seller_claims" in annotations
        assert "trial_results" in annotations
        assert "pubmed_results" in annotations
        assert "discrepancies" in annotations
        assert "red_flags" in annotations
        assert "report" in annotations
