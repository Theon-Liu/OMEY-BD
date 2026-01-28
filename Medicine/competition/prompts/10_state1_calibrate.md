# STATE 1: Calibrate
# 校准阶段
# @version 2.0.0
# @updated 2026-01-28

## 目标

在数据收集前，完成范围锁定和指标校准，确保不遗漏关键数据。

## 合并内容

- 原 STATE 0: Scope Lock（范围锁定）
- 原 STATE 1.5: Endpoint Calibration（指标校准）

---

## 执行流程

```yaml
calibrate_workflow:
  # 步骤1: 范围锁定
  step_1_scope_lock:
    action: "确认评估范围"
    required_params:
      target_asset:
        name: ""           # 管线名称
        target: ""         # 靶点
        mechanism: ""      # 作用机制
        sponsor: ""        # 申办方
      indication_scope:
        primary: ""        # 主适应症
        secondary: []      # 次要适应症
        treatment_line: "" # 治疗线数（一线/二线/三线）
      competition_scope:
        mechanism_class: "" # 机制类别
        include_adjacent: false  # 是否包含相邻机制
        phase_filter: ["已上市", "III期", "II期"]
      evaluation_context:
        purpose: ""        # 投委会/初筛/深度DD
        region: ""         # 中国/全球
        timeline: ""       # 决策时间线
    output: "范围确认表"

  # 步骤2: 指南基准
  step_2_guideline_baseline:
    action: "确认指南推荐的核心指标"
    RA:
      guideline: "ACR/EULAR 2019, 2022 ACR Guideline"
      core_endpoints: [ACR20, ACR50, ACR70, DAS28-CRP]
    CSU:
      guideline: "EAACI/GA²LEN 2022"
      core_endpoints: [UAS7, UAS7=0, ISS7, UCT]
    output: "指南基准表"

  # 步骤3: 竞品天花板
  step_3_competitive_ceiling:
    action: "读取已上市最佳药物数据，判断指标区分度"
    rules:
      RA:
        - if: "竞品 ACR50 > 50%"
          then: "必须收集 ACR70"
        - if: "竞品 ACR70 > 30%"
          then: "关注 ACR90/缓解率"
      CSU:
        - if: "竞品 UAS7 改善 > -20"
          then: "必须收集 UAS7=0"
        - if: "竞品 UAS7=0 > 30%"
          then: "关注持续缓解"
    output: "竞品天花板表 + 升级指标清单"

  # 步骤4: 卖方回避分析
  step_4_seller_avoidance:
    action: "分析卖方材料中展示和回避的指标"
    red_flags:
      - "只展示 ACR50，不展示 ACR70"
      - "只展示 12 周数据"
      - "不提安全性对比"
      - "只展示 vs 安慰剂"
    output: "卖方追问清单"

  # 步骤5: 生成数据收集清单
  step_5_collection_list:
    action: "合并生成 STATE 2 数据收集清单"
    include:
      - 指南核心指标
      - 升级后的更严格指标
      - 卖方回避的指标
      - 安全性指标（SAE、停药率、VTE、感染）
    output: "数据收集清单"
```

---

## 输出模板

**输出路径**: `outputs/{project_name}/{asset}_state1_calibrate.md`

```markdown
# {asset} 校准报告

## 1. 范围确认

| 项目 | 内容 |
|------|------|
| 资产名称 | {name} |
| 靶点 | {target} |
| 机制 | {mechanism} |
| 主适应症 | {indication} |
| 竞争范围 | {mechanism_class} |
| 评估用途 | {purpose} |

## 2. 指南基准

| 适应症 | 指南 | 核心指标 |
|--------|------|----------|
| RA | ACR/EULAR 2019 | ACR50, ACR70, DAS28-CRP |
| CSU | EAACI 2022 | UAS7, UAS7=0, ISS7 |

## 3. 竞品天花板

| 指标 | 当前最佳 | 数据 | 阈值 | 触发升级 |
|------|----------|------|------|----------|
| ACR50 | 乌帕替尼 | 56% | 50% | ✅ 必收 ACR70 |
| UAS7改善 | 瑞米布替尼 | -20 | -20 | ✅ 必收 UAS7=0 |

## 4. 卖方回避分析

| 卖方展示 | 卖方回避 | 红旗 |
|----------|----------|------|
| ACR50 | ACR70 | ⚠️ |
| UAS7改善 | UAS7=0 | ⚠️ |

## 5. 数据收集清单

### 必收指标
- [ ] ACR50 / ACR70
- [ ] UAS7 改善 / UAS7=0
- [ ] SAE 发生率
- [ ] 停药率
- [ ] VTE / 感染率

### 卖方追问清单
1. 请提供 ACR70 数据
2. 请提供 UAS7=0 完全缓解率
3. 请提供 VTE 和感染率数据

---
✅ 校准完成，进入 STATE 2
```

---

## 状态转换

- **通过条件**: 范围已锁定，数据收集清单已生成
- **下一状态**: STATE 2 (Harvest)
- **回退条件**: 无法获取竞品天花板数据
