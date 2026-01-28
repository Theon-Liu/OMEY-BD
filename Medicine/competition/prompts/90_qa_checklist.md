# QA: Quality Assurance
# 质量保证检查清单
# @version 1.0.0
# @updated 2026-01-27

## 目标

在提交 IC 前，确保所有输出符合质量标准。

## 检查清单

### 1. 数据完整性

```yaml
completeness_checks:
  - id: C1
    item: "是否覆盖所有 Phase 2/3 管线？"
    required: true

  - id: C2
    item: "是否包含所有主要机制类别？"
    required: true

  - id: C3
    item: "时间线是否覆盖未来3年？"
    required: true

  - id: C4
    item: "安全性数据是否完整？"
    required: true
```

### 2. 数据准确性

```yaml
accuracy_checks:
  - id: A1
    item: "NCT 编号是否可验证？"
    method: "抽查 3 个 NCT 编号"

  - id: A2
    item: "疗效数据是否与原始来源一致？"
    method: "核对关键数据点"

  - id: A3
    item: "公司名称是否准确？"
    method: "检查收购/更名"
```

### 3. 证据质量

```yaml
evidence_checks:
  - id: E1
    item: "关键结论是否有 A/B 级证据支撑？"
    required: true

  - id: E2
    item: "是否标注了证据等级？"
    required: true

  - id: E3
    item: "是否避免了仅依赖卖方材料？"
    required: true
```

### 4. 格式规范

```yaml
format_checks:
  - id: F1
    item: "Executive Summary 是否在 1 页内？"

  - id: F2
    item: "表格是否清晰可读？"

  - id: F3
    item: "数据来源是否标注？"
```

## QA 签核

```markdown
## QA Checklist Sign-off

| 检查项 | 状态 | 备注 |
|--------|------|------|
| C1-C4  | ✅/❌ |      |
| A1-A3  | ✅/❌ |      |
| E1-E3  | ✅/❌ |      |
| F1-F3  | ✅/❌ |      |

QA 结果: [通过/需修改]
修改建议: [如有]

---
✅ QA 通过，可提交 IC
```

## 状态转换

- **通过条件**: 所有必选项通过
- **完成**: 输出最终报告
- **回退条件**: 有必选项未通过，返回相应状态修改
