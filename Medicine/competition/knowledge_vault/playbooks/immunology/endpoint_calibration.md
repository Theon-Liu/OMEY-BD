# 指标校准方法论 (Endpoint Calibration)
# @version 1.0.0
# @updated 2026-01-28

## 核心原则

**静态规则的问题**：固定的终点优先级（如 ACR50 > ACR70）无法适应竞争格局变化。

**动态校准原则**：根据竞品已达到的水平，动态调整应关注的指标。

---

## 1. 竞品天花板规则 (Competitive Ceiling)

### 1.1 RA 适应症

```yaml
RA_ceiling:
  ACR50:
    current_best: "乌帕替尼 52-56%"
    threshold: 50%
    upgrade_to: ACR70
    rationale: "当竞品ACR50 > 50%时，ACR50已无区分度"

  ACR70:
    current_best: "乌帕替尼 ~30%"
    threshold: 30%
    upgrade_to: ACR90
    rationale: "当竞品ACR70 > 30%时，需要更严格指标"

  DAS28_remission:
    current_best: "~40%"
    threshold: 40%
    upgrade_to: Boolean_remission
    rationale: "DAS28缓解已成常态，需要Boolean缓解"
```

### 1.2 CSU 适应症

```yaml
CSU_ceiling:
  UAS7_change:
    current_best: "瑞米布替尼 -20"
    threshold: -20
    upgrade_to: UAS7_zero_rate
    rationale: "UAS7改善值已无区分度，需要看完全缓解率"

  UAS7_zero:
    current_best: "瑞米布替尼 31%"
    threshold: 30%
    upgrade_to: sustained_response
    rationale: "需要看持续缓解时间"

  UAS7_le6:
    current_best: "~50%"
    threshold: 50%
    upgrade_to: UAS7_zero
    rationale: "良好控制已成常态，需要完全控制"
```

---

## 2. 卖方回避分析规则 (Seller Avoidance)

### 2.1 红旗模式

| 卖方行为 | 可能原因 | 追问问题 |
|----------|----------|----------|
| 只展示 ACR50，不展示 ACR70 | ACR70 数据不理想 | "请提供 ACR70 数据" |
| 只展示 12 周数据 | 24 周数据衰减 | "请提供 24 周和 52 周数据" |
| 不提安全性对比 | 有隐藏的安全性问题 | "请提供与竞品的安全性对比" |
| 只展示 vs 安慰剂 | 无法与活性对照竞争 | "是否有头对头研究计划？" |
| 强调次要终点 | 主要终点可能未达标 | "主要终点的具体数据是什么？" |
| 使用非标准终点 | 标准终点数据不好看 | "为什么不使用 ACR50/UAS7？" |

### 2.2 分析流程

```
1. 列出卖方材料中展示的所有指标
2. 对照指南推荐的核心指标
3. 识别卖方回避的指标
4. 生成追问清单
```

---

## 3. 指标升级触发条件

### 3.1 RA 指标升级矩阵

| 当前指标 | 竞品天花板 | 触发条件 | 升级到 |
|----------|------------|----------|--------|
| ACR20 | 70%+ | 竞品 ACR20 > 70% | ACR50 |
| ACR50 | 50%+ | 竞品 ACR50 > 50% | ACR70 |
| ACR70 | 30%+ | 竞品 ACR70 > 30% | ACR90/缓解率 |
| DAS28-CRP | <3.2 达 40%+ | 竞品缓解率 > 40% | Boolean 缓解 |

### 3.2 CSU 指标升级矩阵

| 当前指标 | 竞品天花板 | 触发条件 | 升级到 |
|----------|------------|----------|--------|
| UAS7 改善 | -20+ | 竞品改善 > -20 | UAS7=0 率 |
| UAS7≤6 | 50%+ | 竞品达 50%+ | UAS7=0 率 |
| UAS7=0 | 30%+ | 竞品达 30%+ | 持续缓解时间 |
| ISS7 改善 | -10+ | 竞品改善 > -10 | ISS7=0 率 |

---

## 4. 数据收集清单生成

### 4.1 必收指标

```yaml
required_endpoints:
  RA:
    efficacy:
      - ACR50 (基础)
      - ACR70 (升级后必收)
      - DAS28-CRP 缓解率
    safety:
      - SAE 发生率
      - 停药率
      - 感染率
      - VTE 发生率 (JAK 抑制剂)
    timepoints:
      - Week 12 (主要)
      - Week 24
      - Week 52

  CSU:
    efficacy:
      - UAS7 改善值 (基础)
      - UAS7=0 完全缓解率 (升级后必收)
      - ISS7 改善值
    safety:
      - SAE 发生率
      - 停药率
      - 感染率
    timepoints:
      - Week 12 (主要)
      - Week 24
```

### 4.2 可选指标

```yaml
optional_endpoints:
  RA:
    - HAQ-DI 功能改善
    - 影像学进展
    - PRO (患者报告结局)

  CSU:
    - DLQI 生活质量
    - UCT 控制评分
    - 复发率
```

---

## 5. 输出模板

### 5.1 指标校准报告

```markdown
## 指标校准报告

### 适应症: [RA/CSU]

### 竞品天花板分析
| 指标 | 当前最佳竞品 | 数据 | 是否触发升级 |
|------|--------------|------|--------------|
| ACR50 | 乌帕替尼 | 56% | ✅ 需要 ACR70 |

### 卖方数据审视
| 卖方展示 | 卖方回避 | 红旗 |
|----------|----------|------|
| ACR50 | ACR70 | ⚠️ |

### 数据收集清单
- [ ] ACR50 (基础)
- [ ] ACR70 (升级必收)
- [ ] 安全性对比

### 卖方追问清单
1. 请提供 ACR70 数据
2. 请提供 24 周数据
```

---

## 6. 当前市场状态快照 (2026年1月)

### 6.1 RA 市场

| 药物 | ACR50 | ACR70 | 来源 |
|------|-------|-------|------|
| 乌帕替尼 15mg | 52% | ~28% | SELECT-EARLY |
| 乌帕替尼 30mg | 56% | ~30% | SELECT-EARLY |
| 托法替布 | 38-46% | ~20% | ORAL Strategy |
| 巴瑞替尼 | 42% | ~22% | PERFECTRA |

**结论**: ACR50 天花板已达 56%，**必须收集 ACR70**

### 6.2 CSU 市场

| 药物 | UAS7 改善 | UAS7=0 | 来源 |
|------|-----------|--------|------|
| 瑞米布替尼 | -20.0 | 31% | REMIX-1/2 |
| 奥马珠单抗 | -20.75 | ~25% | 标签 |
| barzolvolimab | -23.4 | 41% | II期 |

**结论**: UAS7 改善天花板已达 -20+，**必须收集 UAS7=0 完全缓解率**
