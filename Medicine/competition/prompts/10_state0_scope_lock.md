# STATE 0: Scope Lock
# 范围锁定阶段
# @version 1.0.0
# @updated 2026-01-27

## 目标

在开始任何数据收集前，明确并锁定评估范围。

## 必须确认的参数

```yaml
target_asset:
  name: ""              # 管线名称
  target: ""            # 靶点
  mechanism: ""         # 作用机制
  sponsor: ""           # 申办方

indication_scope:
  primary: ""           # 主适应症
  secondary: []         # 次要适应症
  treatment_line: ""    # 治疗线数

competition_scope:
  mechanism_class: ""   # 机制类别（如 JAK inhibitors）
  include_adjacent: false  # 是否包含相邻机制
  phase_filter: ["Phase 2", "Phase 3"]

evaluation_context:
  purpose: ""           # 评估用途（投委会/初筛/深度DD）
  region: ""            # 区域（中国/全球）
  timeline: ""          # 决策时间线
```

## 输出

完成范围锁定后，输出：

```markdown
## Scope Lock Confirmation

### 目标资产
- 名称: [name]
- 靶点: [target]
- 机制: [mechanism]

### 适应症范围
- 主适应症: [indication]
- 治疗线: [line]

### 竞争范围
- 机制类别: [class]
- 阶段筛选: [phases]

### 评估背景
- 用途: [purpose]
- 区域: [region]

---
✅ 范围已锁定，进入 STATE 1
```

## 状态转换

- **通过条件**: 所有必填参数已确认
- **下一状态**: STATE 1 (Search Strategy)
- **回退条件**: 用户要求修改范围
