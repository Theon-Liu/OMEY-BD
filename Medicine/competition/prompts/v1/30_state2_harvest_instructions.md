# STATE 2: Harvest
# 数据收割阶段
# @version 2.0.0
# @updated 2026-01-28

## 目标

基于医药魔方Excel完整清单，逐条核对并收集临床数据，进行PubMed外部验证。

## ⚠️ 核心原则

**错误做法** ❌：从卖方材料出发，材料提到什么就查什么
**正确做法** ✅：以Excel为完整清单，逐条核对

## 数据收集流程

```yaml
harvest_workflow:
  # 步骤0: 检查数据源配置
  step_0_check_manifest:
    action: "读取 _manifest.yaml 确认数据完整性"
    check:
      - is_complete: true/false
      - is_complete_scope: "完整的定义"
    if_complete: "以Excel为唯一清单，逐条核对"
    if_not_complete: "需补充其他数据源"

  # 步骤1: 读取Excel，按阶段分类统计
  step_1_load_excel:
    action: "读取所有医药魔方Excel"
    classify_by_stage:
      - 已上市
      - 申请上市
      - III期
      - II期
      - I期及以下（可选）
    output: |
      统计结果：
      - 已上市: X 个
      - 申请上市: X 个
      - III期: X 个
      - II期: X 个
      总计: X 个管线需核对

  # 步骤2: 逐条核对，确保无遗漏
  step_2_checklist:
    action: "逐条检查每个管线是否已收录到报告"
    for_each_pipeline:
      - 药品名称
      - 靶点/机制
      - 研发阶段
      - 临床数据（如有）
      - 是否已收录: ✅/❌
    output: "遗漏清单"

  # 步骤3: 对关键竞品进行PubMed外部验证
  step_3_pubmed_validation:
    action: "搜索PubMed验证临床数据"
    priority: "已上市 > III期 > II期"
    for_each_key_competitor:
      - 搜索关键研究（参考playbook 6.4节研究名称速查表）
      - 提取终点数据（ACR50/UAS7等）
      - 记录PMID
      - 标注信任度
    output: "外部验证数据表"

  # 步骤4: 合并数据，标注来源
  step_4_merge_data:
    action: "合并Excel数据和PubMed验证数据"
    for_each_data_point:
      - 数据值
      - 来源: Excel/PubMed/卖方材料
      - PMID（如有）
      - 信任度: 高/中/低
```

## 数据质量检查

```yaml
quality_checks:
  completeness:
    - "Excel中所有管线是否已逐条核对"
    - "已上市药物是否全部收录"
    - "关键竞品是否有PubMed验证"

  validation:
    - "已上市药物是否有PMID验证"
    - "III期竞品是否有外部数据"
    - "卖方材料数据是否标注低信任度"

  consistency:
    - "临床终点是否统一（ACR50 vs ACR50）"
    - "时间点是否一致（12周 vs 12周）"
    - "阶段标注是否正确（已上市 vs III期）"
```

## 输出模板

**输出路径**: `outputs/{project_name}/{asset}_state2_harvest_summary.md`

```markdown
## STATE 2 Harvest Summary

### 数据源确认
- manifest.is_complete: [true/false]
- Excel文件: [列表]

### 管线统计（来自Excel）
| 阶段 | 数量 | 已收录 | 遗漏 |
|------|------|--------|------|
| 已上市 | X | X | 0 |
| 申请上市 | X | X | 0 |
| III期 | X | X | 0 |
| II期 | X | X | 0 |
| **总计** | **X** | **X** | **0** |

### PubMed外部验证
| 药品 | 研究 | PMID | 终点 | 数据 |
|------|------|------|------|------|
| 乌帕替尼 | SELECT-EARLY | 32638504 | ACR50 | 52% |
| ... | ... | ... | ... | ... |

### 数据质量
- 管线完整性: ✅ 全部核对
- 外部验证率: X% (已上市药物)
- 信任度标注: ✅ 完成

---
✅ 数据收割完成，进入 STATE 3
```

## 状态转换

- **通过条件**:
  - Excel所有管线已逐条核对
  - 已上市药物有PubMed验证
  - 数据来源和信任度已标注
- **下一状态**: STATE 3 (Normalize)
- **回退条件**: 发现遗漏管线，需补充数据
