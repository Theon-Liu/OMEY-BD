## Agent 调度/评测技术栈详解

- **来源**：AI 整理（基于 FangWang 的方向建议展开）
- **一手信息**：FangWang 建议"算法要往 agent 调度/评测方向走"（2026-02-02 录音）
- **AI 补充**：具体技术栈、框架列表、对比表格均为 AI 基于公开资料整理，非任何人的一手经验
- **日期**：2026-02-09
- **置信度**：中（技术栈信息来自公开资料，但未经用户实践验证，框架生态变化快）

### 内容

#### Agent 调度（Orchestration）

**核心技术点**（AI 整理）：
1. **任务规划与分解**：DAG、动态重规划、Tree-of-Thought/ReAct/Plan-and-Execute
2. **工具选择与路由**：决策优化、成本/延迟/准确率权衡、降级策略
3. **多 Agent 协作**：信息传递、冲突解决、共识机制
4. **记忆与上下文管理**：信息压缩、RAG、记忆优先级排序

**技术栈**（AI 整理，截至 2026-02）：
| 层次 | 具体技术 |
|------|---------|
| 框架 | LangGraph、CrewAI、AutoGen、OpenAI Agents SDK |
| 推理策略 | ReAct、Plan-and-Execute、Reflection、Tree-of-Thought |
| 编排 | DAG 调度、状态机、工作流引擎 |
| 底层 | Function Calling、Tool Use、Structured Output |

#### Agent 评测（Evaluation）

**核心技术点**（AI 整理）：
1. **评测指标设计**：结果正确性、过程合理性、成本效率、鲁棒性
2. **LLM-as-Judge**：用模型评判模型，消除评判偏差
3. **Benchmark**：SWE-bench、WebArena、GAIA、AgentBench
4. **持续监控**：回归测试、A/B 测试、漂移检测

**技术栈**（AI 整理，截至 2026-02）：
| 层次 | 具体技术 |
|------|---------|
| 评测框架 | Braintrust、LangSmith、Arize Phoenix、OpenAI Evals |
| Benchmark | SWE-bench、WebArena、GAIA、AgentBench |
| 可观测性 | LangFuse、Helicone、W&B |
| 统计方法 | ELO 评分、Bradley-Terry、Bootstrap 置信区间 |

#### 推荐背景的可迁移能力（AI 分析）

| 推荐经验 | 迁移到 Agent |
|---------|-------------|
| 效果爬坡方法论 | Agent 评测和优化的核心方法论 |
| 多目标优化 | 调度中的准确率/延迟/成本权衡 |
| 特征工程 | 上下文/记忆管理 |
| AB 测试/监控 | Agent 线上评测和监控 |

### 应用场景

- 制定学习路线时参考
- 面试准备时了解技术栈全貌
- 评估自己的技能差距

### 相关

- [[people/fangwang]] - 方向建议来源
- ai-career/algorithm-positioning.md - 算法定位总览
