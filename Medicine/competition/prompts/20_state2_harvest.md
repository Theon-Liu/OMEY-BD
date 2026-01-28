# STATE 2: Harvest
# 数据收集阶段
# @version 2.0.0
# @updated 2026-01-28

## 目标

基于 STATE 1 的数据收集清单，逐条收集并标准化数据。

## 合并内容

- 原 STATE 2: Harvest（数据收集）
- 原 STATE 3: Normalize（数据标准化）

---

## 执行流程

```yaml
harvest_workflow:
  # 步骤1: 检查数据源
  step_1_check_sources:
    action: "确认可用数据源"
    sources:
      - 医药魔方 Excel（如有）
      - 卖方材料
      - PubMed
      - ClinicalTrials.gov
    check_manifest: "读取 _manifest.yaml 确认数据完整性"

  # 步骤2: 收集目标资产数据
  step_2_target_asset:
    action: "从卖方材料提取目标资产数据"
    extract:
      - 疗效数据（按 STATE 1 清单）
      - 安全性数据
      - 试验设计信息
    mark_missing: "清单中有但卖方未提供的标记为红旗"

  # 步骤3: 收集竞品数据
  step_3_competitors:
    action: "逐个收集竞品数据"
    priority: "已上市 > III期 > II期"
    for_each_competitor:
      - 从 Excel/playbook 获取基础信息
      - PubMed 验证关键数据
      - 记录 PMID
      - 标注证据等级

  # 步骤4: 数据标准化
  step_4_normalize:
    action: "统一数据格式"
    rules:
      drug_name: "使用 INN 名称"
      company: "使用当前控股公司"
      phase: "已上市/申请上市/III期/II期/I期"
      endpoints: "统一时间点（Week 12/24/52）"
      confidence: "high(PMID)/medium(会议)/low(卖方)"

  # 步骤5: 输出结构化数据
  step_5_output:
    action: "生成标准化 JSON + 摘要 Markdown"
    files:
      - "{asset}_state2_data.json"
      - "{asset}_state2_data.md"
```

---

## 数据标准化规则

```yaml
normalization_rules:
  drug_names:
    upadacitinib: ["乌帕替尼", "Rinvoq", "ABT-494"]
    tofacitinib: ["托法替布", "Xeljanz", "CP-690550"]
    baricitinib: ["巴瑞替尼", "Olumiant", "LY3009104"]
    remibrutinib: ["瑞米布替尼", "LOU064"]

  company_names:
    action: "统一公司名称"
    rules:
      - "使用官方注册名称"
      - "处理收购/更名历史"
      - "标注母公司关系"

  phases:
    approved: "已上市"
    submitted: "申请上市"
    phase3: "III期"
    phase2: "II期"
    phase1: "I期"

  endpoints:
    standardize:
      - "ACR20/50/70 → ACR响应率"
      - "DAS28-CRP/ESR → DAS28"
      - "HAQ-DI → 功能评分"
      - "UAS7/ISS7 → 荨麻疹评分"

  confidence_levels:
    high: "RCT + PMID 验证"
    medium: "会议摘要/Poster"
    low: "卖方材料/未验证"

deduplication_rules:
  trial_level:
    key: "NCT_number"
    action: "合并同一试验的多条记录"
  drug_level:
    key: "INN_name"
    action: "合并同一药物的不同拼写"
  publication_level:
    key: "PMID"
    action: "去除重复文献"
```

---

## 输出模板

**JSON 输出**: `outputs/{project_name}/{asset}_state2_data.json`

```json
{
  "meta": {
    "asset": "{asset}",
    "version": "2.0.0",
    "updated": "{date}",
    "state": "STATE 2 Harvest"
  },
  "target_asset": {
    "drug_name": "",
    "efficacy": {},
    "safety": {}
  },
  "competitors": {
    "{indication}": [
      {
        "drug_name": "",
        "efficacy": {},
        "pmid": "",
        "confidence": "high/medium/low"
      }
    ]
  }
}
```

**Markdown 输出**: `outputs/{project_name}/{asset}_state2_data.md`

```markdown
# {asset} 数据收集报告

## 数据源
- Excel: {files}
- PubMed: {count} 篇验证
- 卖方材料: {files}

## 目标资产数据
| 指标 | 数据 | 来源 | 信任度 |
|------|------|------|--------|
| ACR50 | X% | 卖方 | 低 |
| ACR70 | ❌ | 未提供 | 红旗 |

## 竞品数据
| 药物 | ACR50 | ACR70 | PMID | 信任度 |
|------|-------|-------|------|--------|
| 乌帕替尼 | 52% | 33% | 32638504 | 高 |

---
✅ 数据收集完成，进入 STATE 3
```

---

## 状态转换

- **通过条件**: 清单指标已收集，数据已标准化
- **下一状态**: STATE 3 (Benchmark)
- **回退条件**: 关键竞品数据缺失
