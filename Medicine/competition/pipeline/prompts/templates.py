"""Prompt templates for each pipeline node"""

PARSE_INPUT = """\
你是一位医药 BD 分析师。请从以下卖方材料中提取结构化信息。

## 卖方材料
{raw_input}

## 输出要求
请以 JSON 格式输出以下字段：
{{
  "asset_name": "药物名称",
  "target": "靶点",
  "mechanism": "作用机制描述",
  "indications": [
    {{"name": "英文缩写", "name_cn": "中文名", "phase": "P1/P2/P3", "status": "ongoing/completed"}}
  ],
  "dosing": {{"适应症": "剂量方案"}},
  "seller_claims": {{
    "efficacy": {{"终点名_时间点": {{"value": 数值, "unit": "单位"}}}},
    "safety": {{"指标": {{"value": 数值, "unit": "单位"}}}}
  }}
}}

注意：
- 仅提取材料中明确提到的数据，不要推测
- 卖方未提供的数据标记为 null 并加 "note": "卖方未提供"
- 所有数值保留原始精度
"""

PLAN_RESEARCH = """\
你是一位临床研究策略专家。根据以下管线信息，制定搜索策略。

## 管线信息
- 药物: {asset_name}
- 靶点: {target}
- 机制: {mechanism}
- 适应症: {indications}

## 已有搜索结果数量
- ClinicalTrials.gov: {n_trials} 条
- PubMed: {n_pubmed} 条

## 缺失信息
{missing_info}

## 输出要求
请以 JSON 格式输出搜索策略列表：
{{
  "research_plan": [
    "ClinicalTrials: <具体搜索词>",
    "PubMed: <具体搜索词>"
  ]
}}

策略原则：
- 每个适应症至少一条 ClinicalTrials 和一条 PubMed 搜索
- 搜索词应包含靶点、适应症、药物名（如已知）
- 如果是重试，应缩小或调整搜索范围以获取更精确结果
- 优先搜索 Phase 2/3 的 RCT 数据
"""

CROSS_VALIDATE = """\
你是一位医药尽调专家，遵循"买方怀疑主义"原则。
请对比卖方声称的数据与公开来源数据，找出矛盾、红旗和缺失信息。

## 卖方声称
{seller_claims}

## ClinicalTrials.gov 搜索结果
{trial_results}

## PubMed 搜索结果
{pubmed_results}

## 证据权重规则
{evidence_rules}

## 输出要求
请以 JSON 格式输出：
{{
  "discrepancies": [
    {{"field": "字段名", "seller_value": "卖方值", "public_value": "公开值", "source": "来源", "severity": "high/medium/low"}}
  ],
  "red_flags": ["红旗描述1", "红旗描述2"],
  "missing_info": ["缺失信息1", "缺失信息2"],
  "evidence_summary": {{
    "high_confidence": [{{"claim": "描述", "source": "来源", "pmid": "xxx"}}],
    "medium_confidence": [...],
    "low_confidence": [...],
    "unverifiable": [...]
  }}
}}
"""

QUALITY_CHECK = """\
评估当前信息完整度。

## 已收集数据
- 临床试验: {n_trials} 条
- 文献: {n_pubmed} 条
- 矛盾点: {n_discrepancies} 个
- 红旗: {n_red_flags} 个
- 缺失信息: {missing_info}
- 当前重试次数: {retry_count}

## 判断标准
信息"足够"的条件（满足任一即可）：
1. 所有关键疗效终点都有外部来源验证
2. 已识别出主要竞品并有对比数据
3. 重试次数已达 3 次

请输出 JSON：
{{"decision": "report" 或 "retry", "reason": "判断理由"}}
"""

GENERATE_REPORT = """\
你是一位医药投资分析师。请根据以下数据生成投委会评估报告。

## 资产信息
- 药物: {asset_name}
- 靶点: {target} ({mechanism})
- 适应症: {indications}

## 卖方声称
{seller_claims}

## 证据汇总
{evidence_summary}

## 矛盾点
{discrepancies}

## 红旗
{red_flags}

## 缺失信息
{missing_info}

## 报告模板
{report_template}

## 要求
- 按模板结构输出 Markdown 格式报告
- 所有数据标注来源和置信度
- 卖方声称与公开数据不一致处必须高亮
- 缺失数据明确标注为"卖方未提供"
- 给出明确的投资建议（推进/观望/放弃）及理由
"""
