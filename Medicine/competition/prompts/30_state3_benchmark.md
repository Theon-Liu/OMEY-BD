# STATE 3: Benchmark
# 对标分析阶段
# @version 2.0.0
# @updated 2026-01-28

## 目标

对 STATE 2 收集的数据进行竞争对标分析，生成可视化对比。

## 来源

- 原 STATE 4: Benchmark（对标分析）

---

## 执行流程

```yaml
benchmark_workflow:
  # 步骤1: 疗效对标
  step_1_efficacy:
    action: "生成疗效对比表"
    dimensions:
      - primary_endpoint（主要终点）
      - secondary_endpoints（次要终点）
      - onset_of_action（起效时间）
      - durability（持久性）
    output: "疗效对比表"

  # 步骤2: 安全性对标
  step_2_safety:
    action: "生成安全性对比表"
    dimensions:
      - SAE_rate（严重不良事件）
      - discontinuation_rate（停药率）
      - class_specific_risks（类效应风险）
    output: "安全性对比表"

  # 步骤3: 竞争定位
  step_3_positioning:
    action: "生成竞争定位矩阵"
    dimensions:
      - 疗效 vs 安全性
      - 口服 vs 注射
      - 新药 vs 成熟药
    output: "定位矩阵图"

  # 步骤4: 试验设计对比
  step_4_trial_design:
    action: "对比试验设计差异"
    dimensions:
      - sample_size（样本量）
      - control_arm（对照组）
      - patient_population（患者人群）
      - duration（试验时长）
    output: "试验设计对比表"

  # 步骤5: 时间线分析
  step_5_timeline:
    action: "分析开发时间线"
    dimensions:
      - current_phase（当前阶段）
      - expected_approval（预计获批）
      - regulatory_pathway（监管路径）
    output: "时间线图"

  # 步骤6: 关键洞察
  step_6_insights:
    action: "总结 SWOT 分析"
    sections:
      - Strengths（优势）
      - Weaknesses（劣势）
      - Opportunities（机会）
      - Threats（威胁）
    output: "关键洞察"
```

---

## 对标模板

```markdown
## 疗效对标

| 药物 | 靶点 | 剂量 | 主要终点 | Week 12 | Week 24 | 证据 |
|------|------|------|----------|---------|---------|------|
| TLL-018 | JAK1/TYK2 | 30mg BID | ACR50 | 72% | - | 卖方 |
| 乌帕替尼 | JAK1 | 15mg QD | ACR50 | 52% | 60% | RCT |

## 安全性对标

| 药物 | SAE | 停药率 | VTE | 感染 | 带状疱疹 |
|------|-----|--------|-----|------|----------|
| TLL-018 | 1.3% | 0% | ❌ | ❌ | - |
| 乌帕替尼 | 3-5% | 2-4% | ✓ | ✓ | ✓ |

## 竞争定位

| 药物 | 定位 | 差异化点 | 威胁等级 |
|------|------|----------|----------|
| 乌帕替尼 | 标杆 | 最强疗效 | 高 |
| TLL-018 | 挑战者 | 双靶点 | 待验证 |

## 关键洞察

### 优势
- ...

### 劣势
- ...

### 机会
- ...

### 威胁
- ...
```

---

## 输出

**输出路径**: `outputs/{project_name}/{asset}_state3_benchmark.md`

完成对标分析后，生成：
1. 疗效对比表
2. 安全性对比表
3. 竞争定位矩阵
4. SWOT 分析
5. 试验设计对比表
6. 时间线图
7. 数据追问清单（基于分析发现的缺口）

---

## 状态转换

- **通过条件**: 对标分析完成，数据支撑充分
- **下一状态**: STATE 4 (Output)
- **回退条件**: 数据缺失严重，需返回 STATE 2 补充
