# STATE 1.5: Endpoint Calibration
# 指标校准阶段
# @version 1.5.0
# @updated 2026-01-28

## 目标

在数据收集（STATE 2）之前，校准应该关注的临床指标，避免遗漏关键数据。

## 核心原则

**问题**：静态的终点优先级无法适应竞争格局变化。
**解决**：根据竞品天花板动态调整指标收集清单。

---

## 执行流程

```yaml
endpoint_calibration_workflow:
  # 步骤1: 查询指南基准
  step_1_guideline_baseline:
    action: "确认指南推荐的核心指标"
    RA:
      guideline: "ACR/EULAR 2019, 2022 ACR Guideline"
      core_endpoints:
        - ACR20/50/70
        - DAS28-CRP
        - CDAI/SDAI
        - Boolean 缓解
    CSU:
      guideline: "EAACI/GA²LEN/EuroGuiDerm/APAAACI 2022"
      core_endpoints:
        - UAS7
        - ISS7
        - UCT
        - DLQI

  # 步骤2: 计算竞品天花板
  step_2_competitive_ceiling:
    action: "读取已上市最佳药物的数据"
    for_each_endpoint:
      - 查找该指标的最佳竞品数据
      - 判断是否超过升级阈值
      - 记录天花板值
    output: "竞品天花板表"

  # 步骤3: 判断指标升级
  step_3_endpoint_upgrade:
    action: "根据天花板判断是否需要升级指标"
    rules:
      RA:
        - if: "竞品 ACR50 > 50%"
          then: "必须收集 ACR70"
        - if: "竞品 ACR70 > 30%"
          then: "关注 ACR90/缓解率"
      CSU:
        - if: "竞品 UAS7 改善 > -20"
          then: "必须收集 UAS7=0 率"
        - if: "竞品 UAS7=0 > 30%"
          then: "关注持续缓解时间"
    output: "升级后的指标清单"

  # 步骤4: 卖方回避分析
  step_4_seller_avoidance:
    action: "分析卖方材料中展示和回避的指标"
    check:
      - 卖方展示了哪些指标
      - 卖方回避了哪些指标
      - 是否有红旗模式
    red_flags:
      - "只展示 ACR50，不展示 ACR70"
      - "只展示 12 周数据"
      - "不提安全性对比"
      - "只展示 vs 安慰剂"
    output: "卖方追问清单"

  # 步骤5: 生成数据收集清单
  step_5_data_collection_list:
    action: "合并生成最终的数据收集清单"
    include:
      - 指南推荐的核心指标
      - 升级后的更严格指标
      - 卖方回避但应该收集的指标
    output: "STATE 2 数据收集清单"
```

---

## 输出模板

**输出路径**: `outputs/{project_name}/{asset}_state1.5_calibration.md`

```markdown
# {asset} 指标校准报告

## 1. 指南基准

| 适应症 | 指南 | 核心指标 |
|--------|------|----------|
| RA | ACR/EULAR 2019 | ACR50, ACR70, DAS28-CRP |
| CSU | EAACI 2022 | UAS7, ISS7, UAS7=0 |

## 2. 竞品天花板

| 指标 | 当前最佳 | 数据 | 阈值 | 触发升级 |
|------|----------|------|------|----------|
| ACR50 | 乌帕替尼 | 56% | 50% | ✅ |
| UAS7改善 | 瑞米布替尼 | -20 | -20 | ✅ |

## 3. 指标升级决策

| 基础指标 | 升级到 | 原因 |
|----------|--------|------|
| ACR50 | ACR70 | 竞品 ACR50 已达 56% |
| UAS7改善 | UAS7=0 | 竞品改善已达 -20 |

## 4. 卖方回避分析

| 卖方展示 | 卖方回避 | 红旗 | 追问 |
|----------|----------|------|------|
| ACR50 | ACR70 | ⚠️ | 请提供 ACR70 数据 |

## 5. 数据收集清单

### 必收指标
- [ ] ACR50 (基础)
- [ ] ACR70 (升级必收)
- [ ] UAS7 改善 (基础)
- [ ] UAS7=0 率 (升级必收)

### 安全性指标
- [ ] SAE 发生率
- [ ] 停药率
- [ ] 感染率

### 卖方追问清单
1. 请提供 ACR70 数据
2. 请提供 24 周和 52 周数据
3. 请提供与竞品的安全性对比
```

---

## 状态转换

- **通过条件**:
  - 竞品天花板已计算
  - 指标升级决策已完成
  - 数据收集清单已生成
- **下一状态**: STATE 2 (Harvest)
- **回退条件**: 无法获取竞品数据，需补充信息
