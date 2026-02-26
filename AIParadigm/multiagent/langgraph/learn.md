# LangGraph 快速入门 — 为你定制的学习指南

> 背景：你是推荐/营销算法工程师，熟悉 Python，已部署 OpenClaw 多 Agent 系统，
> 正在将搜索能力矩阵等模块拆分部署到云服务器。本文用你的实际项目做案例。

## 目录

1. [LangGraph 是什么](#1-langgraph-是什么)
2. [核心概念（5 分钟理解）](#2-核心概念)
3. [最小可运行示例](#3-最小可运行示例)
4. [你的项目怎么映射到 LangGraph](#4-项目映射)
5. [多 Agent 协作模式](#5-多-agent-协作模式)
6. [与 OpenClaw 的结合点](#6-与-openclaw-的结合点)
7. [学习路线图](#7-学习路线图)

---

## 1. LangGraph 是什么

一句话：**用有向图来编排 LLM Agent 的 Python 框架**。

你可以把它理解为"代码版的 n8n"——n8n 用可视化节点编排工作流，
LangGraph 用 Python 代码定义节点和边，但能处理更复杂的分支、循环和状态管理。

和你已有经验的对应关系：

| 你已经会的 | LangGraph 对应概念 |
|-----------|-------------------|
| n8n 节点 | Node（Python 函数） |
| n8n 连线 | Edge（节点间的边） |
| n8n 条件分支 | Conditional Edge（条件路由） |
| OpenClaw Agent 的 session 状态 | State（TypedDict 定义的状态对象） |
| dermina 三步流水线（采集→筛选→触达） | 三个 Node 串联的 Graph |

核心优势：
- **状态持久化**：每一步的结果都保存在 State 里，可回溯、可恢复
- **条件路由**：根据上一步结果动态决定下一步走哪个分支
- **人工介入**：可以在任意节点暂停，等人工确认后继续
- **可观测性**：每一步的输入输出都可追踪，方便调试

## 2. 核心概念

### 2.1 State — 全局状态

State 就是一个 TypedDict，定义了整个图执行过程中共享的数据结构。
类比：你 dermina 项目里飞书多维表格的那些字段（已申请/已通过/已拉群），就是一种"状态"。

```python
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]  # 对话历史，自动追加
    current_step: str                         # 当前步骤
    data: dict                                # 中间数据
```

关键点：`Annotated[list, add_messages]` 表示新消息是**追加**到列表，不是覆盖。
这和你 dermina 的状态机思路一致——状态是累积的，不是替换的。

### 2.2 Node — 执行单元

Node 就是一个普通 Python 函数，接收 State，返回要更新的字段。

```python
def collect_data(state: State) -> dict:
    """采集节点 — 类比 dermina step1 爬虫采集"""
    # 调用爬虫、API 等
    raw_data = scraper.run(state["data"]["target_url"])
    return {"data": {"raw": raw_data}, "current_step": "collected"}

def filter_data(state: State) -> dict:
    """筛选节点 — 类比 dermina step2 数据筛选"""
    filtered = [d for d in state["data"]["raw"] if d["followers"] > 1000]
    return {"data": {**state["data"], "filtered": filtered}}
```

### 2.3 Edge — 连接节点

```python
from langgraph.graph import StateGraph, START, END

graph = StateGraph(State)
graph.add_node("collect", collect_data)
graph.add_node("filter", filter_data)

# 普通边：collect 完了走 filter
graph.add_edge(START, "collect")
graph.add_edge("collect", "filter")
graph.add_edge("filter", END)
```

### 2.4 Conditional Edge — 条件路由（核心能力）

这是 LangGraph 比简单流水线强的地方。类比你 dermina 的状态机：
已申请 → 已通过走"拉群"，被拒绝走"标记跳过"。

```python
def route_after_filter(state: State) -> str:
    """根据筛选结果决定下一步"""
    if len(state["data"]["filtered"]) == 0:
        return "no_results"    # 没有合格数据，走报告节点
    return "reach_out"         # 有数据，走触达节点

graph.add_conditional_edges(
    "filter",
    route_after_filter,
    {"reach_out": "reach_out_node", "no_results": "report_node"}
)
```

### 2.5 工具调用 — 让 LLM 调用外部函数

LangGraph 里 LLM 可以声明要调用哪些工具，框架自动执行并把结果喂回去。
类比：你 OpenClaw 里 Agent 调用搜索能力矩阵、调用 Playwright 抓取页面。

```python
from langchain_core.tools import tool

@tool
def search_feishu(query: str) -> str:
    """搜索飞书多维表格中的达人数据"""
    # 调用飞书 API
    return feishu_client.search(query)

@tool
def check_wechat_status(kol_name: str) -> str:
    """检查 KOL 的微信添加状态"""
    return wechat_client.get_status(kol_name)

# 绑定工具到 LLM
tools = [search_feishu, check_wechat_status]
model_with_tools = ChatOpenAI(model="gpt-4").bind_tools(tools)
```

### 2.6 人工介入 — interrupt

在关键决策点暂停，等人工确认。类比：dermina 里"已申请"状态等人工确认通过。

```python
from langgraph.types import interrupt

def reach_out_node(state: State):
    """触达前需要人工确认"""
    kol_list = state["data"]["filtered"]
    # 暂停，展示待触达列表给用户确认
    approved = interrupt({"待确认的 KOL 列表": kol_list})
    return {"data": {**state["data"], "approved": approved}}
```

---

## 3. 最小可运行示例

安装：

```bash
pip install langgraph langchain-openai
```

一个完整的最小图——模拟你 dermina 的"采集→筛选→输出"：

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# 1. 定义状态
class BDState(TypedDict):
    kol_list: list       # 原始 KOL 列表
    qualified: list      # 筛选后的列表
    step: str

# 2. 定义节点
def collect(state: BDState) -> dict:
    """模拟采集"""
    fake_data = [
        {"name": "达人A", "followers": 50000, "category": "美妆"},
        {"name": "达人B", "followers": 800, "category": "美妆"},
        {"name": "达人C", "followers": 12000, "category": "护肤"},
    ]
    return {"kol_list": fake_data, "step": "collected"}

def filter_kol(state: BDState) -> dict:
    """筛选粉丝数 > 1000 的"""
    qualified = [k for k in state["kol_list"] if k["followers"] > 1000]
    return {"qualified": qualified, "step": "filtered"}

def output_result(state: BDState) -> dict:
    """输出结果"""
    print(f"合格 KOL: {len(state['qualified'])} 个")
    for k in state["qualified"]:
        print(f"  - {k['name']} ({k['followers']} 粉丝)")
    return {"step": "done"}

# 3. 构建图
graph = StateGraph(BDState)
graph.add_node("collect", collect)
graph.add_node("filter", filter_kol)
graph.add_node("output", output_result)

graph.add_edge(START, "collect")
graph.add_edge("collect", "filter")
graph.add_edge("filter", "output")
graph.add_edge("output", END)

# 4. 编译并运行
app = graph.compile()
result = app.invoke({"kol_list": [], "qualified": [], "step": ""})
```

运行输出：
```
合格 KOL: 2 个
  - 达人A (50000 粉丝)
  - 达人C (12000 粉丝)
```

---

## 4. 项目映射

你手上的项目怎么用 LangGraph 改造？逐个分析：

### 4.1 dermina BD 自动化（改造价值：高）

当前：Playwright 爬虫 + 飞书读写 + 微信自动化，三步脚本串联。

LangGraph 改造后的图结构：

```
START → 采集Agent → 筛选Agent → 路由判断
                                  ├─ 有合格KOL → 触达Agent → 状态回写飞书 → END
                                  └─ 无合格KOL → 报告Agent → END
```

改造收益：
- 每一步的状态持久化，中断后可从断点恢复（现在脚本挂了要从头跑）
- 条件路由替代硬编码 if-else，新增筛选规则只需加节点
- 人工介入点：触达前暂停确认，避免误触达

### 4.2 Medicine/competition 医药管线评估（改造价值：高）

```
START → 数据采集Agent(爬取管线数据)
      → 分析Agent(竞品对比、阶段评估)
      → 路由判断
          ├─ 需要补充数据 → 回到采集Agent（循环）
          └─ 数据充分 → 报告生成Agent → END
```

这里的**循环**是 LangGraph 的杀手级特性——分析发现数据不够，
自动回到采集节点补数据，这在简单流水线里很难实现。

### 4.3 ShopingAgent 电商工作流（改造价值：中高）

当前用 n8n 编排。LangGraph 可以替代 n8n 的核心决策链：

```
START → 需求理解Agent → 商品匹配Agent → 路由
                                        ├─ 匹配度高 → 推荐Agent → END
                                        ├─ 匹配度低 → 追问Agent → 回到需求理解
                                        └─ 无匹配 → 兜底Agent → END
```

建议：n8n 做触发和通知，LangGraph 做核心决策，两者互补。

### 4.4 搜索能力矩阵（你正在拆分部署的）

这个和 LangGraph 天然契合——多搜索引擎的调度本身就是一个图：

```
START → 查询理解Node → 引擎选择Router
                        ├─ 中文内容 → SerpAPI百度Node
                        ├─ 英文内容 → BraveSearchNode
                        └─ 通用 → WebSearchNode
      → 结果聚合Node → 质量评估Node → 路由
                                      ├─ 结果充分 → END
                                      └─ 结果不足 → 切换引擎（循环）
```

这比你现在 CLAUDE.md 里写的"3 次失败切换"规则更灵活——
可以根据查询语义预判用哪个引擎，而不是等失败了才切换。

---

## 5. 多 Agent 协作模式

LangGraph 支持三种主要的多 Agent 协作模式，对应不同场景：

### 5.1 Supervisor 模式（主管调度）

一个"主管 Agent"负责分配任务给"工人 Agent"，收集结果后决定下一步。

```
Supervisor → Worker1（搜索）
           → Worker2（分析）
           → Worker3（写报告）
```

适合你的场景：Medicine/competition 医药管线评估。
主管 Agent 理解用户需求，分配给采集、分析、报告三个专业 Agent。

```python
from langgraph.graph import StateGraph, START, END

def supervisor(state):
    """主管决定下一步交给谁"""
    if state["step"] == "init":
        return {"next_worker": "collector", "step": "collecting"}
    elif state["step"] == "collected":
        return {"next_worker": "analyzer", "step": "analyzing"}
    elif state["step"] == "analyzed":
        return {"next_worker": "reporter", "step": "reporting"}
    return {"next_worker": "done", "step": "complete"}

def route_to_worker(state) -> str:
    return state["next_worker"]
```

### 5.2 Handoff 模式（接力传递）

Agent 之间直接传递控制权，不需要中央调度。
类比：dermina 三步流水线，step1 完了直接交给 step2。

```
Agent1(采集) → Agent2(筛选) → Agent3(触达)
```

最简单，适合流程固定的场景。你大部分项目目前都适合这个模式。

### 5.3 Swarm 模式（群体协作）

多个 Agent 并行工作，结果汇总。
适合你的搜索能力矩阵——同时发多个搜索引擎，结果聚合。

```python
from langgraph.graph import StateGraph, START, END

def fan_out(state):
    """并行分发到多个搜索引擎"""
    return {"queries": [
        {"engine": "brave", "query": state["query"]},
        {"engine": "serpapi", "query": state["query"]},
        {"engine": "tavily", "query": state["query"]},
    ]}

# LangGraph 支持 Send API 实现并行
from langgraph.types import Send

def dispatch_searches(state):
    return [Send("search_node", q) for q in state["queries"]]
```

### 模式选型速查

| 你的项目 | 推荐模式 | 原因 |
|---------|---------|------|
| dermina BD | Handoff | 流程固定，三步串联 |
| Medicine/competition | Supervisor | 需要动态决策，可能循环补数据 |
| ShopingAgent | Supervisor | 多分支决策，需要中央调度 |
| 搜索能力矩阵 | Swarm | 多引擎并行，结果聚合 |
| live-ai-assistant | Handoff | 意图→检索→回答，线性流程 |

---

## 6. 与 OpenClaw 的结合点

你已经在 Mac mini 上跑了 OpenClaw + 多个 Agent（Matrix/xinye/qianhong/yanxu），
并且正在把搜索能力矩阵等模块拆分部署到云服务器。LangGraph 可以在两个层面和它结合：

### 6.1 OpenClaw Agent 内部用 LangGraph 编排

OpenClaw 的每个 Agent 内部可以用 LangGraph 来组织复杂逻辑。
比如 Matrix Agent 的"8 维度进化评估"，可以拆成 8 个评估节点的图：

```
START → 维度1评估 → 维度2评估 → ... → 维度8评估 → 汇总 → END
```

或者用 Swarm 模式并行评估 8 个维度，最后汇总。

### 6.2 云服务器上的独立 LangGraph 服务

你正在拆分部署的搜索能力矩阵，可以做成一个独立的 LangGraph 服务：

```
云服务器：LangGraph 搜索服务（FastAPI 包装）
  ├─ /search 接口 → 触发搜索图
  ├─ 图内部：引擎选择 → 并行搜索 → 结果聚合 → 质量评估
  └─ 返回结构化结果

Mac mini OpenClaw Agent → 调用云服务器的 /search 接口
Windows Claude Code → 也可以调用同一个接口
```

这样搜索能力就从 OpenClaw 里解耦出来了，任何客户端都能用。

### 6.3 LangGraph Platform（可选）

LangGraph 官方提供了 LangGraph Platform（原 LangServe），
可以把编译好的图直接部署为 API 服务，自带状态持久化和监控。
但这是付费服务，你可以先用 FastAPI 自己包装，后续再评估是否迁移。

---

## 7. 学习路线图

基于你的背景和项目，建议的学习路径：

### 第一阶段：跑通基础（建议第一周）

- [ ] 安装 langgraph + langchain-openai
- [ ] 跑通本文第 3 节的最小示例
- [ ] 修改示例：把 fake_data 换成真实的飞书 API 调用
- [ ] 理解 State、Node、Edge、Conditional Edge 四个核心概念

### 第二阶段：改造 dermina（建议第二周）

- [ ] 用 Handoff 模式重写 dermina 三步流水线
- [ ] 加入条件路由（筛选后无结果 → 调整筛选条件重试）
- [ ] 加入 interrupt 人工确认点（触达前确认 KOL 列表）
- [ ] 对比改造前后：断点恢复、状态追踪的体验差异

### 第三阶段：搜索能力矩阵服务化（建议第三周）

- [ ] 用 Swarm 模式实现多引擎并行搜索
- [ ] 用 FastAPI 包装成 HTTP 服务，部署到云服务器
- [ ] OpenClaw Agent 通过 API 调用搜索服务
- [ ] 替代现有的"3 次失败切换"硬编码规则

### 第四阶段：Supervisor 模式进阶

- [ ] 用 Supervisor 模式重构 Medicine/competition
- [ ] 实现"分析发现数据不足 → 自动回到采集"的循环
- [ ] 学习 LangGraph 的 checkpointing（状态持久化到数据库）

### 关键资源

| 资源 | 链接 | 说明 |
|------|------|------|
| 官方 Quickstart | https://docs.langchain.com/oss/python/langgraph/quickstart | 最权威的入门 |
| GitHub 仓库 | https://github.com/langchain-ai/langgraph | 源码和 examples |
| Real Python 教程 | https://realpython.com/langgraph-python/ | 手把手教程，适合系统学习 |
| DataCamp 对比文 | https://www.datacamp.com/tutorial/crewai-vs-langgraph-vs-autogen | 框架对比参考 |

