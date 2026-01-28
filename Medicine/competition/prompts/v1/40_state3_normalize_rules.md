# STATE 3: Normalize
# 数据标准化阶段
# @version 1.5.0
# @updated 2026-01-28

## 目标

将原始数据转换为标准化格式，便于对比分析。

## 标准化规则

```yaml
normalization_rules:
  drug_names:
    action: "统一药物名称"
    rules:
      - "使用 INN 名称作为主键"
      - "保留商品名作为别名"
      - "处理拼写变体"

  company_names:
    action: "统一公司名称"
    rules:
      - "使用官方注册名称"
      - "处理收购/更名历史"
      - "标注母公司关系"

  phases:
    mapping:
      "Phase 1": "P1"
      "Phase 1/2": "P1/2"
      "Phase 2": "P2"
      "Phase 2/3": "P2/3"
      "Phase 3": "P3"
      "Approved": "Approved"

  endpoints:
    standardize:
      - "ACR20/50/70 → ACR响应率"
      - "DAS28-CRP/ESR → DAS28"
      - "HAQ-DI → 功能评分"
```

## 去重规则

```yaml
deduplication:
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

## 输出

**输出路径**: `outputs/{project_name}/{asset}_state3_normalized.json`

### 输出格式

```yaml
normalized_pipeline:
  drug_name: ""
  inn_name: ""
  company: ""
  target: ""
  mechanism: ""
  phase: ""
  indication: ""
  trials:
    - nct_id: ""
      status: ""
      enrollment: 0
      primary_endpoint: ""
      results_available: false
  publications:
    - pmid: ""
      title: ""
      journal: ""
      year: 0
```

## 状态转换

- **通过条件**: 数据已标准化，去重完成
- **下一状态**: STATE 4 (Benchmark)
- **回退条件**: 标准化规则不适用，需人工干预
