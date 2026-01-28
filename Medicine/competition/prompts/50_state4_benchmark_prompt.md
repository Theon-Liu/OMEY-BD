# STATE 4: Benchmark
# 对标分析阶段
# @version 1.0.0
# @updated 2026-01-27

## 目标

对标准化数据进行竞争对标分析。

## 分析维度

```yaml
benchmark_dimensions:
  efficacy_comparison:
    metrics:
      - primary_endpoint_response
      - secondary_endpoints
      - onset_of_action
      - durability
    visualization: "疗效对比表"

  safety_comparison:
    metrics:
      - serious_adverse_events
      - discontinuation_rate
      - class_specific_risks
    visualization: "安全性对比表"

  trial_design:
    metrics:
      - sample_size
      - control_arm
      - patient_population
      - duration
    visualization: "试验设计对比"

  development_timeline:
    metrics:
      - current_phase
      - expected_approval
      - regulatory_pathway
    visualization: "时间线图"
```

## 对标模板

```markdown
## 疗效对标

| 药物 | 主要终点 | Week 12 | Week 24 | Week 52 | 证据等级 |
|------|----------|---------|---------|---------|----------|
| [A]  | ACR50    | X%      | X%      | X%      | A        |
| [B]  | ACR50    | X%      | X%      | X%      | B        |

## 安全性对标

| 药物 | SAE率 | 停药率 | 感染 | 带状疱疹 | VTE |
|------|-------|--------|------|----------|-----|
| [A]  | X%    | X%     | X%   | X%       | X%  |
| [B]  | X%    | X%     | X%   | X%       | X%  |

## 竞争定位

| 药物 | 定位 | 差异化点 | 威胁等级 |
|------|------|----------|----------|
| [A]  | First mover | 长期数据 | 高 |
| [B]  | Fast follower | 安全性 | 中 |
```

## 输出

**输出路径**: `outputs/{project_name}/{asset}_state4_benchmark.md`

完成对标分析后，生成：
1. 疗效对比表
2. 安全性对比表
3. 竞争定位矩阵
4. 时间线图
5. 关键洞察总结

## 状态转换

- **通过条件**: 对标分析完成，数据支撑充分
- **下一状态**: STATE 5 (IC Output)
- **回退条件**: 数据缺失，需补充收集
