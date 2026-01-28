# STATE 4: Output
# 输出阶段
# @version 2.0.0
# @updated 2026-01-28

## 目标

生成投委会报告，并完成质量检查。

## 合并内容

- 原 STATE 5: IC Output（投委会输出）
- 原 QA: Quality Assurance（质量检查）

---

## 执行流程

```yaml
output_workflow:
  # 步骤1: 生成 IC 报告
  step_1_ic_report:
    action: "生成投委会报告"
    sections:
      - executive_summary: "1页，结论先行"
      - competition_landscape: "2-3页，管线列表+时间线"
      - efficacy_benchmark: "1-2页，疗效对比表"
      - safety_benchmark: "1页，安全性对比"
      - competitive_positioning: "1页，定位矩阵"
      - recommendation: "建议动作"
      - appendix: "数据来源、方法论"

  # 步骤2: 质量检查
  step_2_qa_check:
    action: "执行 QA 检查清单"
    checklist:
      completeness:
        - "是否覆盖所有关键竞品"
        - "是否包含所有主要机制"
        - "安全性数据是否完整"
      accuracy:
        - "关键数据是否有 PMID 验证"
        - "公司名称是否准确"
      evidence:
        - "关键结论是否有证据支撑"
        - "是否标注了证据等级"
        - "是否避免仅依赖卖方材料"
      format:
        - "Executive Summary 是否在 1 页内"
        - "表格是否清晰可读"
        - "数据来源是否标注"

  # 步骤3: 生成追问清单
  step_3_followup:
    action: "汇总所有红旗，生成追问清单"
    priority:
      P0: "必须获取，否则无法决策"
      P1: "重要，影响估值"
      P2: "可选，锦上添花"

  # 步骤4: 签核
  step_4_signoff:
    action: "生成 QA 签核表"
    result: "通过/有条件通过/不通过"
```

---

## IC 报告模板

```markdown
# {asset} 竞争格局分析
# IC Report | 投委会报告

## Executive Summary

### 一句话结论
[用一句话总结竞争格局对该资产的影响]

### 关键发现
| # | 发现 | 影响 |
|---|------|------|
| 1 | ... | ... |
| 2 | ... | ... |
| 3 | ... | ... |

### 竞争威胁评级
| 维度 | 评级 | 说明 |
|------|------|------|
| {indication} 市场威胁 | 高/中/低 | ... |

### 建议
| 优先级 | 建议 |
|--------|------|
| 必须 | ... |
| 建议 | ... |
```

---

## QA 检查清单

```markdown
## QA Checklist Sign-off

| 检查项 | 状态 | 备注 |
|--------|------|------|
| C1 覆盖关键竞品 | ✅/❌ | |
| C2 包含主要机制 | ✅/❌ | |
| C3 安全性数据完整 | ✅/❌ | |
| A1 数据有 PMID 验证 | ✅/❌ | |
| A2 公司名称准确 | ✅/❌ | |
| E1 结论有证据支撑 | ✅/❌ | |
| E2 标注证据等级 | ✅/❌ | |
| E3 避免仅依赖卖方 | ✅/❌ | |
| F1 Executive Summary | ✅/❌ | |
| F2 表格清晰 | ✅/❌ | |
| F3 来源标注 | ✅/❌ | |

**QA 结果**: [通过/有条件通过/不通过]
**条件**: [如有]

---
✅ QA 通过，可提交 IC
```

---

## 输出文件

| 文件 | 说明 |
|------|------|
| `ic_report_{asset}_{date}.md` | IC 报告 |
| `ic_report_{asset}_{date}.pdf` | IC 报告 PDF |
| `qa_signoff_{asset}_{date}.md` | QA 签核表 |

---

## 状态转换

- **通过条件**: IC 报告生成，QA 检查通过
- **完成**: 流程结束，输出最终报告
- **回退条件**: QA 不通过，返回相应 STATE 修改
