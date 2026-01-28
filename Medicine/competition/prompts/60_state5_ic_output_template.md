# STATE 5: IC Output
# 投委会输出阶段
# @version 1.0.0
# @updated 2026-01-27

## 目标

将分析结果压缩为投委会可用的决策材料。

## 输出

**输出路径**: `outputs/{project_name}/ic_report_{asset}_{date}.md`

## 输出格式

### Executive Summary (1页)

```markdown
# [资产名称] 竞争格局分析

## 一句话结论
[用一句话总结竞争格局对该资产的影响]

## 关键发现
1. [发现1]
2. [发现2]
3. [发现3]

## 竞争威胁评级
- 整体威胁: [高/中/低]
- 时间窗口: [X年]

## 建议
- [具体建议]
```

### 详细报告结构

```yaml
report_sections:
  1_executive_summary:
    length: "1页"
    content: "结论、关键发现、建议"

  2_competition_landscape:
    length: "2-3页"
    content: "管线列表、机制分布、时间线"

  3_efficacy_benchmark:
    length: "1-2页"
    content: "疗效对比表、关键差异"

  4_safety_benchmark:
    length: "1页"
    content: "安全性对比、风险提示"

  5_competitive_positioning:
    length: "1页"
    content: "定位矩阵、差异化分析"

  6_appendix:
    content: "数据来源、方法论、原始数据"
```

## 质量要求

```yaml
ic_quality_standards:
  data_sourcing:
    - "所有数据必须有来源标注"
    - "关键数据必须多源验证"

  presentation:
    - "结论先行"
    - "数据支撑"
    - "风险提示"

  format:
    - "表格优于文字"
    - "图表辅助理解"
    - "附录保留细节"
```

## 状态转换

- **通过条件**: IC 材料生成完成
- **下一状态**: QA (Quality Assurance)
- **回退条件**: 需要补充分析
