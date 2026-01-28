# Pipeline Evaluation Factory
# 管线评估工厂 v2.0

## 工厂定义

这是一个状态机驱动的管线评估系统，用于生成投委会级别的分析报告。

---

## 状态机流程 (4 步)

```
STATE 1: Calibrate → STATE 2: Harvest → STATE 3: Benchmark → STATE 4: Output
```

---

## STATE 1: Calibrate（校准）

### 必填输入
```yaml
pipeline:
  name: ""           # 管线名称
  target: ""         # 靶点
  indication: ""     # 适应症
  phase: ""          # 开发阶段
  sponsor: ""        # 申办方

evaluation:
  purpose: ""        # 评估用途（投委会/初筛/深度DD）
  region: ""         # 区域（中国/全球）
```

### 执行内容
1. 范围锁定
2. 指南基准查询
3. 竞品天花板计算
4. 卖方回避分析
5. 生成数据收集清单

### 输出
- 数据收集清单
- 卖方追问清单

---

## STATE 2: Harvest（收集）

### 执行内容
1. Excel 逐条核对（如有）
2. PubMed 外部验证
3. 数据标准化

### 输出
- `{asset}_state2_data.json`
- `{asset}_state2_data.md`

---

## STATE 3: Benchmark（对标）

### 执行内容
1. 疗效对标表
2. 安全性对标表
3. 竞争定位矩阵
4. SWOT 分析

### 输出
- `{asset}_state3_benchmark.md`

---

## STATE 4: Output（输出）

### 执行内容
1. 生成 IC 报告
2. QA 检查
3. 生成追问清单

### 输出
- `ic_report_{asset}_{date}.md`
- `qa_signoff_{asset}_{date}.md`

---

## 使用方式

```
用户: 使用 Pipeline Evaluation Factory

管线名称: TLL-018
靶点: JAK1/TYK2
适应症: RA, CSU
阶段: Phase 3
材料来源: [附件]
评估用途: 投委会
```

系统将按 STATE 1 → 2 → 3 → 4 顺序执行，每步完成后暂停确认。
