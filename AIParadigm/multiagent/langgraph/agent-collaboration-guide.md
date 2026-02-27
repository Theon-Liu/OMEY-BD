# Agent 协作使用范式 — 从运维者到架构师

> 前置阅读：[LangGraph 快速入门](./langgraph/learn.md)（你已完成的基础概念）
> 本文定位：补上"使用范式"和"评测"两块短板，帮你从"会跑多个 Agent"进化到"会设计 Agent 协作系统"

## 目录

1. [认知升级：单 Agent vs Multi-Agent 的决策框架](#1-认知升级)
2. [六大编排模式深度解析](#2-六大编排模式)
3. [Anthropic 的实战经验（最值得学的）](#3-anthropic-实战经验)
4. [生产环境最佳实践](#4-生产环境最佳实践)
5. [Agent 评测方法论](#5-agent-评测方法论)
6. [OpenClaw + LangGraph 结合方案](#6-openclaw--langgraph-结合)
7. [你的行动路线图](#7-行动路线图)

---

## 1. 认知升级

### 1.1 你现在在哪

你已经有的能力：
- 部署和运维 4 个 OpenClaw Agent（Matrix/xinye/qianhong/yanxu）
- 心跳巡检、session 防爆、自愈系统
- 通过 GitHub 做 Claude Code ↔ Matrix 双向协作

你缺的是：
- **什么时候该用 multi-agent，什么时候单 agent 就够了？**
- **选了 multi-agent，用哪种编排模式？**
- **怎么评估 agent 系统的质量？**

### 1.2 第一原则：先证明单 Agent 不够用

Anthropic 和 Microsoft 都强调同一个观点：

> "只有在复杂度能明显改善结果时才增加复杂度。"

判断标准：

| 复杂度级别 | 什么时候用 | 你的项目举例 |
|-----------|-----------|-------------|
| 直接 LLM 调用 | 分类、摘要、翻译等单步任务 | 录音转写后的摘要提取 |
| 单 Agent + 工具 | 单领域内的多样查询 | live-ai-assistant 直播问答 |
| Multi-Agent | 跨领域、需要并行、或需要安全隔离 | dermina BD 全流程、搜索能力矩阵 |

**反模式警告**："Bag of Agents" — 简单堆叠 agent 数量，不设计协调拓扑，会导致 17x 错误放大。
生产环境建议保持 3-7 个 agent，超过 7 个用层级结构管理。

### 1.3 两种编排哲学

OpenAI 把编排分为两大类，这个分类很重要：

**代码驱动编排**（你更熟悉的）：
- 开发者通过代码逻辑控制 agent 流程
- 确定性强，成本可预测
- 适合流程固定的场景（dermina 三步流水线）

**LLM 驱动编排**（你需要学的）：
- LLM 自主规划，决定使用哪些 agent
- 灵活但不可预测
- 适合开放式任务（医药管线评估中"数据不够自动补采"）

你的进化路径：代码驱动 → 混合编排 → 在关键决策点引入 LLM 驱动。

---

## 2. 六大编排模式

learn.md 里讲了 Handoff/Supervisor/Swarm 三种，这里补全到六种，并给出更精确的选型指导。

### 2.1 Sequential（顺序流水线）

```
Agent1 → Agent2 → Agent3 → 输出
```

- 每个 agent 处理上一个的输出，线性链式
- 最简单，最容易调试
- 缺点：早期失败会级联传播，无法并行
- 你的场景：dermina step1→step2→step3，录音处理（转写→摘要→归档）

### 2.2 Concurrent（并发扇出/扇入）

```
         ┌→ Agent1(基本面) ─┐
输入 ──→ ├→ Agent2(技术面) ─┼→ 聚合 → 输出
         └→ Agent3(情绪面) ─┘
```

- 多个 agent 同时独立处理同一输入，结果聚合
- 降低延迟，提供多视角
- 缺点：结果冲突时需要解决策略
- 你的场景：搜索能力矩阵（多引擎并行搜索）

LangGraph 实现用 `Send` API：
```python
from langgraph.types import Send

def dispatch(state):
    return [Send("search", {"engine": e, "query": state["query"]})
            for e in ["brave", "serpapi", "tavily"]]
```

### 2.3 Handoff（动态移交）

```
Agent1 ──评估──→ 自己处理 or 移交给 Agent2
                                    ↓
                              Agent2 处理 or 移交给 Agent3
```

- 同一时间只有一个 agent 活跃
- agent 自主决定是自己处理还是移交
- 缺点：可能出现无限移交循环，需要设置终止条件
- 你的场景：客服分诊（技术问题→技术 agent，账单问题→财务 agent）

LangGraph 实现用 `create_handoff_tool()`：
```python
from langgraph_swarm import create_handoff_tool

agent_a = create_react_agent(
    model=llm,
    tools=[tool_a, create_handoff_tool(agent_name="agent_b")],
    prompt="遇到护肤类问题移交给 agent_b..."
)
```

### 2.4 Supervisor（监督者）

```
         Supervisor（中央调度）
        ↙      ↓       ↘
  Worker1   Worker2   Worker3
  (采集)    (分析)    (报告)
```

- 中央监督者分解任务、委派、监控、验证、综合
- 透明可审计，集中控制
- 缺点：监督者可能成为瓶颈，token 预算压力大
- 你的场景：Medicine/competition（动态决策+循环补数据）

LangGraph 实现：
```python
from langgraph_supervisor import create_supervisor

workflow = create_supervisor(
    [collector_agent, analyzer_agent, reporter_agent],
    model=llm,
    prompt="分配采集任务给 collector，分析给 analyzer，报告给 reporter"
)
app = workflow.compile()
```

关键配置 — 消息历史模式：
- `full_history`：worker 能看到所有历史（适合需要上下文的场景）
- `last_message`：worker 只看到最新指令（适合独立任务，省 token）

### 2.5 Group Chat（群聊协作）

```
  Agent1 ←→ Agent2
    ↕    Chat    ↕
  Agent3 ←→ Agent4
     (Chat Manager 协调)
```

- 多个 agent 在共享对话线程中协作
- 适合需要共识的决策、Maker-Checker 验证循环
- 缺点：agent 超过 3 个时难以控制，对话可能陷入无限循环
- 你的场景：代码审查（生成→评审→修改→再评审）

### 2.6 Magentic（动态任务账本）

```
Manager ──→ 构建任务账本 ──→ 与专家协商
   ↑                            ↓
   └──── 迭代调整 ←──── 执行并反馈
```

- Manager 动态构建和维护任务列表，与专业 agent 协商制定方案
- 高度自适应，支持回溯和计划调整
- 缺点：收敛慢，成本不可预测
- 你的场景：SRE 事故响应、开放式研究任务

### 2.7 模式选型决策树

```
你的任务是什么？
│
├─ 流程固定，步骤明确 → Sequential
│
├─ 多个独立子任务可并行 → Concurrent
│
├─ 需要根据内容动态选专家 → Handoff
│
├─ 需要中央控制和审计 → Supervisor
│
├─ 需要多方讨论达成共识 → Group Chat
│
└─ 开放式问题，无预定义路径 → Magentic
```

**你的项目映射更新**（比 learn.md 更精确）：

| 项目 | 推荐模式 | 原因 |
|------|---------|------|
| dermina BD | Sequential + Handoff | 主流程串联，异常时动态移交 |
| Medicine/competition | Supervisor | 需要循环补数据，中央决策 |
| 搜索能力矩阵 | Concurrent | 多引擎并行，结果聚合 |
| ShopingAgent | Supervisor | 多分支决策，需要中央调度 |
| live-ai-assistant | Sequential | 意图→检索→回答，线性 |
| OpenClaw 进化评估 | Concurrent | 8 维度可并行评估 |

---

## 3. Anthropic 实战经验

这部分是整个调研中最有价值的内容。Anthropic 自己做了一个 Multi-Agent Research System，公开了详细的工程经验。

### 3.1 架构：Lead Agent + Subagent

```
用户查询 → Lead Agent (Claude Opus)
              ├→ Subagent 1 (Claude Sonnet) — 搜索方向A
              ├→ Subagent 2 (Claude Sonnet) — 搜索方向B
              └→ Subagent 3 (Claude Sonnet) — 搜索方向C
           ← 汇总结果 ← 各 Subagent 返回
```

量化结果：
- 比单 agent 提升 **90.2%** 研究质量
- Token 消耗是普通对话的 **~15x**
- 并行工具调用将复杂查询研究时间降低 **最高 90%**

### 3.2 六条关键经验

**经验1："像你的 agent 一样思考"**
- 模拟 agent 的行为来发现失败模式
- 你拿到一个模糊查询，你会怎么搜？agent 也会这样搜
- 对应你的实践：你调试 OpenClaw 时的"全链路排查"思维

**经验2：详细的委派指令**
- 不是说"去搜索"，而是说"搜索 X 领域，关注 Y 指标，输出 Z 格式，不要做 W"
- 包含：目标、输出格式、工具使用指导、边界约束

**经验3：显式缩放努力**
- 简单查询：1 agent，3-10 次工具调用
- 复杂查询：10+ subagent，每个 3+ 工具调用
- 踩坑：简单查询也生成 50 个 subagent → 浪费 token

**经验4：先广后窄的搜索策略**
- 先用宽泛关键词获取全貌
- 再用精确关键词深入特定方向
- 对应你的搜索能力矩阵设计

**经验5：让 Claude 改进工具描述**
- 把工具描述交给 LLM 优化，任务完成率提升 40%
- 这个技巧你可以直接用在 OpenClaw 的 Skills 描述上

**经验6：Artifact 系统避免"传话游戏"**
- Subagent 写输出到文件系统，传递轻量引用
- 不要在 agent 间传递完整内容，会导致上下文膨胀
- 对应你的 GitHub 信息中转方案（已经在用了）

### 3.3 生产部署方案

**状态管理**：从 checkpoint 恢复而非重启（你 OpenClaw 的 session 防爆是类似思路）

**调试**：全链路 tracing 监控决策模式（不记录对话内容，保护隐私）

**部署**：Rainbow Deployment — 逐步切换流量，新旧版本并行运行
- 比蓝绿部署更安全，可以 10%→30%→50%→100% 逐步放量

**上下文管理**：
- 完成一个阶段后做摘要，释放上下文空间
- 外部存储详细上下文，agent 只持有摘要引用
- 新 subagent 用干净上下文启动，避免历史噪声

---

## 4. 生产环境最佳实践

### 4.1 上下文管理（最容易踩坑的）

问题：每个 agent 添加推理和工具结果，上下文窗口快速增长。

解决方案：
1. 每次 agent 转换时，决定下一个 agent **需要什么上下文**（不是全部传递）
2. 使用压缩技术：摘要、选择性裁剪
3. 跨多次交互的编排：将共享状态持久化到外部存储
4. 持久化状态范围最小化

你的实践对照：你 CLAUDE.md 里的"搜索策略"就是一种上下文管理 — 告诉 agent 该用什么工具、什么顺序，而不是让它自己摸索。

### 4.2 可靠性设计

核心原则：**表面化错误，而非隐藏**

- 下游 agent 需要知道上游出了什么问题
- 验证 agent 输出再传递 — 低置信度/格式错误/跑题的响应会级联传播
- 实现超时和重试机制
- 考虑 circuit breaker 模式（连续失败 N 次后熔断）
- Agent 间计算隔离，避免共享 API 端点导致限流

你已经在做的：OpenClaw 的心跳巡检、自愈系统就是可靠性设计。

### 4.3 成本优化

Multi-agent 的 token 开销约 **15x**，必须精打细算：

1. **按任务复杂度分配模型** — 分类/提取/格式化用小模型（Haiku），推理/决策用大模型（Opus）
2. 监控每个 agent 和每次编排运行的 token 消耗
3. Agent 间应用上下文压缩减少 token 传递量
4. 只在高价值任务上使用 multi-agent

### 4.4 安全

- 每个 agent 遵循最小权限原则
- Agent 间实现认证和安全通信
- 在编排的多个点应用内容安全护栏（输入、工具调用、工具响应、最终输出）

---

## 5. Agent 评测方法论

这是你短板中的短板。评测不是"跑通了就行"，而是系统性地衡量 agent 的质量。

### 5.1 九个核心评测维度

| 维度 | 说明 | 你关心的程度 |
|------|------|-------------|
| 任务完成度 | agent 是否正确完成目标 | ★★★★★ |
| 工具使用正确性 | 是否选对工具、参数是否正确 | ★★★★★ |
| 推理质量 | 规划是否合理、步骤是否高效 | ★★★★ |
| 延迟 | 完成任务的时间和步骤数 | ★★★ |
| 成本 | token 消耗和 API 费用 | ★★★★ |
| 可靠性 | 多次运行结果的一致性 | ★★★★★ |
| 安全性 | 是否遵守策略、避免有害操作 | ★★★ |
| 多轮一致性 | 对话过程中的连贯性 | ★★★ |
| 鲁棒性 | 面对噪声/模糊输入的表现 | ★★★★ |

### 5.2 Anthropic 的评测框架（推荐你用这个）

两类 Eval：
- **Capability Evals**：初始通过率低，针对困难任务持续改进
- **Regression Evals**：维持 ~100% 通过率，防止性能退化
- 当 capability eval 饱和后，晋升为 regression suite

三类 Grader：
- **Code-based**：字符串匹配、单元测试 — 快速可复现但脆弱
- **Model-based**：LLM-as-judge，基于评分标准打分 — 灵活但需校准
- **Human**：金标准 — 昂贵且慢

关键指标：
- `pass@k`：k 次尝试中至少 1 次成功（"能做到就行"）
- `pass^k`：k 次尝试全部成功（面向用户的可靠性要求）

实施路线：
1. 从 20-50 个真实失败案例开始
2. 转化为测试用例
3. 构建隔离测试环境
4. 定期审查 agent 执行记录

### 5.3 DeepEval 的分层评测（开源，推荐上手）

端到端层：
- `TaskCompletionMetric` — 任务完成了吗？
- `ConversationCompleteness` — 对话完整吗？
- `TurnRelevancy` — 每轮回复相关吗？

组件层：
- `ToolCorrectnessMetric` — 选对工具了吗？
- `ArgumentCorrectnessMetric` — 参数对了吗？
- `StepEfficiencyMetric` — 步骤够精简吗？

```python
from deepeval.metrics import TaskCompletionMetric, ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase

# 定义测试用例
test_case = LLMTestCase(
    input="帮我搜索粉丝数>1万的美妆达人",
    actual_output=agent_output,
    tools_called=agent_tools_log,
    expected_tools=["search_feishu", "filter_kol"]
)

# 运行评测
metric = ToolCorrectnessMetric()
metric.measure(test_case)
print(f"工具正确性: {metric.score}")
```

### 5.4 评测工具选型

| 你的场景 | 推荐工具 | 理由 |
|---------|---------|------|
| LangGraph 项目评测 | LangSmith | 原生集成，开箱即用 |
| 需要自托管/数据主权 | Langfuse（开源） | 可完全控制，渐进式接入 |
| 需要完整指标体系 | DeepEval（开源） | 6 个内置 agent 指标，CI/CD 友好 |
| 快速 prompt 测试 | Promptfoo | 轻量 YAML 配置，零代码 |

建议组合：**DeepEval（评测指标）+ Langfuse（可观测性）**
- 覆盖 LangSmith 大部分能力，且开源免费
- 不绑定 LangChain 生态

### 5.5 瑞士奶酪模型（多层评估互补）

Anthropic 的生产评测策略，单一方法无法覆盖所有失败模式：

```
第1层：自动化 Eval（开发阶段，快速迭代）
第2层：生产监控（大规模 ground truth）
第3层：A/B 测试（用户结果验证）
第4层：用户反馈（发现意外问题）
第5层：人工 Transcript 审查（质量校准）
```

你可以先从第1层开始，逐步建立。

---

## 6. OpenClaw + LangGraph 结合

### 6.1 互补关系

两者解决不同层面的问题：

```
LangGraph: "什么时候运行什么"（编排层）
OpenClaw:  "谁来执行、出问题了怎么办"（执行层+可靠性层）
```

### 6.2 三种结合模式

**模式A：OpenClaw 作为 MCP Server**
- OpenClaw 原生支持 MCP 协议
- 将 OpenClaw 的 Skills 暴露为 MCP 工具
- LangGraph 节点通过 MCP 协议调用

```
LangGraph DAG
  ├── Triage Node ──→ OpenClaw MCP Server（工具调用）
  ├── Research Node ──→ OpenClaw MCP Server（搜索/抓取）
  └── Draft Node ──→ OpenClaw MCP Server（生成回复）
```

**模式B：OpenClaw 作为执行后端**
- LangGraph 做编排逻辑
- OpenClaw 负责实际的工具执行（浏览器自动化、文件操作、消息发送）
- 当遇到限流时，OpenClaw 的 session recovery 自动重试

**模式C：LangGraph 服务化，OpenClaw 调用**
- 你的搜索能力矩阵用 LangGraph 编排，FastAPI 包装成 HTTP 服务
- 部署到云服务器
- OpenClaw Agent 通过 API 调用搜索服务

```
云服务器：LangGraph 搜索服务（FastAPI）
  ├─ /search → 触发搜索图
  └─ 图内部：引擎选择 → 并行搜索 → 结果聚合

Mac mini OpenClaw Agent → POST /search
Windows Claude Code → POST /search
```

### 6.3 推荐你的起步方案

先用**模式C**，因为：
1. 你已经在拆分搜索能力矩阵到云服务器
2. LangGraph 的 Concurrent 模式天然适合多引擎搜索
3. FastAPI 包装后，任何客户端都能用
4. 不需要改动 OpenClaw 的现有架构

---

## 7. 行动路线图

基于你的背景，比 learn.md 里的路线图更具体：

### 阶段1：跑通 LangGraph 基础

- [ ] `pip install langgraph langchain-openai`
- [ ] 跑通 learn.md 第3节的最小示例
- [ ] 用 LangGraph Studio 可视化你的图（免费）
- [ ] 理解 checkpoint 机制：中断后从断点恢复

### 阶段2：搜索能力矩阵服务化（第一个实战项目）

为什么选这个：你正在做，且 Concurrent 模式最直观。

- [ ] 用 Concurrent 模式实现多引擎并行搜索
- [ ] 加入质量评估节点（结果不足时自动切换引擎）
- [ ] 用 FastAPI 包装成 HTTP 服务
- [ ] 部署到云服务器，OpenClaw 通过 API 调用
- [ ] 替代 CLAUDE.md 里的"3 次失败切换"硬编码规则

### 阶段3：dermina BD 流程改造

- [ ] 用 Sequential 模式重写三步流水线
- [ ] 加入 Handoff（异常时动态移交）
- [ ] 加入 interrupt 人工确认点
- [ ] 接入 DeepEval 评测：TaskCompletion + ToolCorrectness

### 阶段4：Supervisor 模式 + 评测体系

- [ ] 用 Supervisor 模式重构 Medicine/competition
- [ ] 实现"数据不足→自动回到采集"的循环
- [ ] 搭建 Langfuse 可观测性（自托管）
- [ ] 建立 Regression Eval Suite（从真实失败案例开始）

### 阶段5：面试准备

你要往 agent 方向转型，面试时需要能讲清楚：
- [ ] 六大编排模式的适用场景和 trade-off
- [ ] Anthropic 的 multi-agent 实战经验（量化数据）
- [ ] 你自己的 OpenClaw + LangGraph 实践
- [ ] Agent 评测的维度和方法论

---

## 附录：关键资源

| 资源 | 链接 | 价值 |
|------|------|------|
| Anthropic - Building Effective Agents | https://www.anthropic.com/engineering/building-effective-agents | 必读，第一原则 |
| Anthropic - Multi-Agent Research System | https://www.anthropic.com/engineering/multi-agent-research-system | 必读，实战经验 |
| Anthropic - Demystifying Evals | https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents | 必读，评测框架 |
| Microsoft - AI Agent Design Patterns | https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns | 六大模式参考 |
| LangGraph Supervisor | https://github.com/langchain-ai/langgraph-supervisor-py | 代码参考 |
| DeepEval 文档 | https://deepeval.com/guides/guides-ai-agent-evaluation | 评测上手 |
| Langfuse 文档 | https://langfuse.com/ | 可观测性 |
| TDS - Bag of Agents 反模式 | https://towardsdatascience.com/why-your-multi-agent-system-is-failing-escaping-the-17x-error-trap-of-the-bag-of-agents/ | 避坑 |
