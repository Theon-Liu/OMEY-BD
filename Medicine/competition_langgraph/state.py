"""PipelineState definition - based on TLL-018 normalized JSON schema"""
from __future__ import annotations

from typing import TypedDict, Annotated
from operator import add


class PipelineState(TypedDict, total=False):
    # --- Input ---
    raw_input: str                      # 卖方材料原文

    # --- Parsed (parse_input) ---
    asset_name: str                     # 药物名称
    target: str                         # 靶点
    mechanism: str                      # 作用机制
    indications: list[dict]             # [{name, name_cn, phase, status}]
    dosing: dict                        # {indication: dosing_str}
    seller_claims: dict                 # 卖方声称的疗效/安全性数据

    # --- Research (plan_research) ---
    research_plan: list[str]            # 搜索策略列表

    # --- Search results (search_trials / search_pubmed) ---
    trial_results: Annotated[list[dict], add]   # ClinicalTrials.gov
    pubmed_results: Annotated[list[dict], add]  # PubMed

    # --- Validation (cross_validate) ---
    discrepancies: list[dict]           # 矛盾点
    red_flags: list[str]               # 红旗
    missing_info: list[str]            # 缺失信息
    evidence_summary: dict             # 证据汇总（按置信度分级）

    # --- Control ---
    retry_count: int                    # 重试次数
    _decision: str                      # quality_check 路由决策 (retry/report)

    # --- Output ---
    report: str                         # 最终报告 (Markdown)
