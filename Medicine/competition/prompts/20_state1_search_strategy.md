# STATE 1: Search Strategy
# 搜索策略阶段
# @version 1.0.0
# @updated 2026-01-27

## 目标

基于锁定的范围，制定全面的搜索策略。

## 搜索维度

```yaml
search_dimensions:
  clinical_trials:
    source: ClinicalTrials.gov
    query_template: |
      ({indication}) AND ({mechanism_class}) AND
      (Phase 2 OR Phase 3) AND (Recruiting OR Active OR Completed)
    fields_to_extract:
      - NCT_number
      - title
      - sponsor
      - phase
      - status
      - enrollment
      - primary_endpoint
      - start_date
      - completion_date

  publications:
    source: PubMed
    query_template: |
      ({indication}[MeSH]) AND ({mechanism}[Title/Abstract]) AND
      (clinical trial[pt] OR randomized[Title/Abstract])
    filters:
      - publication_date: last_5_years
      - article_type: clinical_trial

  regulatory:
    sources:
      - FDA_drugs@fda
      - EMA_public_assessment
    search_for:
      - approval_status
      - label_updates
      - safety_communications
```

## 查询包选择

根据适应症选择预设查询包：

```yaml
query_pack_mapping:
  rheumatoid_arthritis:
    pack: "query_packs/ra_jak_queries.yaml"

  chronic_spontaneous_urticaria:
    pack: "query_packs/csu_queries.yaml"

  atopic_dermatitis:
    pack: "query_packs/ad_queries.yaml"
```

## 输出

```markdown
## Search Strategy Confirmation

### ClinicalTrials.gov 查询
- 查询语句: [query]
- 预期结果数: [estimate]

### PubMed 查询
- 查询语句: [query]
- 过滤条件: [filters]

### 监管数据源
- FDA: [specific search]
- EMA: [specific search]

---
✅ 搜索策略已确认，进入 STATE 2
```

## 状态转换

- **通过条件**: 搜索策略已确认，查询语句已验证
- **下一状态**: STATE 2 (Harvest)
- **回退条件**: 查询结果为空或范围需调整
