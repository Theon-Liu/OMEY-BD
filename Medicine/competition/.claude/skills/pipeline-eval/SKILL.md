---
name: pipeline-eval
description: 执行医药管线评估工作流。当用户要求评估管线、进行尽调、分析药品时使用此技能。
context: fork
agent: general-purpose
allowed-tools: WebFetch, WebSearch, Read, Write, Grep, Glob, mcp__playwright__*
---

# 医药管线评估工作流

## 执行流程

按照以下状态机顺序执行，每个 STATE 完成后暂停等待用户确认：

### STATE 0: Scope Lock (范围锁定)
1. 确认管线基本信息：名称、靶点、适应症、阶段
2. 明确评估目的：投委会/初筛/竞品分析
3. 确定数据需求范围

### STATE 1: Search Strategy (搜索策略)
1. 制定搜索关键词组合
2. 确定数据源优先级：ClinicalTrials.gov > PubMed > FDA/EMA > 行业报告
3. 设定搜索时间范围

### STATE 2: Harvest (数据采集)
1. 使用 `/clinical-search` 获取临床试验数据
2. 使用 `/pubmed-search` 获取文献数据
3. 使用 Playwright 访问监管机构网站
4. 记录所有数据来源

### STATE 3: Normalize (数据标准化)
1. 使用 `/data-normalize` 统一数据格式
2. 填充标准化模板
3. 标注数据可信度等级

### STATE 4: Benchmark (对标分析)
1. 使用 `/competitor-scan` 识别竞品
2. 对比关键指标：疗效、安全性、进度
3. 评估竞争优劣势

### STATE 5: IC Output (投委会输出)
1. 使用 `/ic-report` 生成报告
2. 填写风险评估矩阵
3. 给出投资建议

## 输出要求

每个 STATE 完成后输出：
```
## STATE X: [名称] 完成 ✓

### 本阶段输出
[关键输出摘要]

### 待确认项
- [ ] 项目1
- [ ] 项目2

### 下一步: STATE Y: [名称]
[下一阶段预览]

---
请确认是否继续，或提供补充/修改意见。
```
