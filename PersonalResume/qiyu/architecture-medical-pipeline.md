# 医药管线 AI 尽调系统 — 架构图

> Multi-Agent Pharmaceutical Pipeline Due Diligence System

---

## 系统架构总览

```mermaid
graph TB
    subgraph INPUT["📥 输入层"]
        A1["卖方材料<br/>(PDF/文本)"]
        A2["用户查询<br/>(药物名/适应症)"]
    end

    subgraph ORCHESTRATION["🧠 智能调度层 — LangGraph DAG Engine"]
        direction TB
        B1["🔍 Node 1: 输入解析<br/>parse_input<br/><i>LLM 结构化提取</i>"]
        B2["📋 Node 2: 研究规划<br/>plan_research<br/><i>AI 自主制定检索策略</i>"]

        subgraph PARALLEL["⚡ 并行检索（Send API 扇出）"]
            direction LR
            B3["🏥 Node 3: 临床试验检索<br/>search_trials<br/><i>ClinicalTrials.gov API</i>"]
            B4["📚 Node 4: 医学文献检索<br/>search_pubmed<br/><i>PubMed E-utilities</i>"]
        end

        B5["🔀 Node 5: 交叉验证<br/>cross_validate<br/><i>多源数据比对 + 矛盾检测</i>"]
        B6{"🚦 Node 6: 质量关卡<br/>quality_check<br/><i>LLM-as-Judge 评估</i>"}
        B7["📊 Node 7: 报告生成<br/>generate_report<br/><i>结构化尽调报告</i>"]
    end

    subgraph DATASOURCE["🌐 外部数据源"]
        direction LR
        C1["ClinicalTrials.gov<br/><i>FDA 官方临床试验库</i>"]
        C2["PubMed / NCBI<br/><i>3600万+ 医学论文</i>"]
        C3["LLM API<br/><i>Claude / GPT-4</i>"]
    end

    subgraph OUTPUT["📤 输出层"]
        D1["📑 尽调报告<br/>(Markdown)"]
        D2["⚠️ 红旗清单<br/>(Red Flags)"]
        D3["📊 证据分级表<br/>(高/中/低/不可验证)"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B2 --> B4
    B3 --> B5
    B4 --> B5
    B5 --> B6
    B6 -->|"✅ 通过"| B7
    B6 -->|"🔄 重试 (≤3次)"| B2
    B3 -.-> C1
    B4 -.-> C2
    B1 -.-> C3
    B5 -.-> C3
    B7 -.-> C3
    B7 --> D1
    B7 --> D2
    B7 --> D3

    classDef input fill:#e1f5fe,stroke:#0288d1,stroke-width:2px
    classDef node fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef parallel fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
    classDef gate fill:#fce4ec,stroke:#c62828,stroke-width:2px
    classDef data fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef output fill:#fff9c4,stroke:#f9a825,stroke-width:2px

    class A1,A2 input
    class B1,B2,B5,B7 node
    class B3,B4 parallel
    class B6 gate
    class C1,C2,C3 data
    class D1,D2,D3 output
```

---

## 核心数据流 — PipelineState 状态演进

```mermaid
stateDiagram-v2
    [*] --> raw_input: 卖方材料输入

    raw_input --> Parsed: Node1 LLM解析
    state Parsed {
        asset_name: 药物名称
        target: 靶点
        mechanism: 作用机制
        indications: 适应症列表
        seller_claims: 卖方声称数据
    }

    Parsed --> Planned: Node2 研究规划
    state Planned {
        research_plan: 检索策略列表
    }

    Planned --> Searched: Node3+4 并行检索
    state Searched {
        trial_results: 临床试验数据(累积)
        pubmed_results: 文献数据(累积)
    }

    Searched --> Validated: Node5 交叉验证
    state Validated {
        discrepancies: 矛盾点
        red_flags: 红旗警告
        evidence_summary: 证据分级汇总
    }

    Validated --> QualityGate: Node6 质量评估
    QualityGate --> Planned: 不达标(retry≤3)
    QualityGate --> Report: 达标
    state Report {
        report: Markdown尽调报告
    }

    Report --> [*]
```

---

## 证据可信度分级体系

```mermaid
graph LR
    subgraph EVIDENCE["证据分级 Evidence Grading"]
        direction TB
        E1["🟢 高可信度 HIGH<br/>多源交叉验证一致<br/><i>ClinicalTrials + PubMed 数据吻合</i>"]
        E2["🟡 中可信度 MEDIUM<br/>单一权威来源<br/><i>仅 ClinicalTrials 或仅 PubMed</i>"]
        E3["🟠 低可信度 LOW<br/>间接推断<br/><i>相关药物/靶点的类推数据</i>"]
        E4["🔴 不可验证 UNVERIFIABLE<br/>无公开数据支撑<br/><i>仅有卖方声称，无法独立验证</i>"]
    end

    E1 --- E2 --- E3 --- E4

    classDef high fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    classDef medium fill:#fff9c4,stroke:#f9a825,stroke-width:2px
    classDef low fill:#ffe0b2,stroke:#ef6c00,stroke-width:2px
    classDef unverifiable fill:#ffcdd2,stroke:#c62828,stroke-width:2px

    class E1 high
    class E2 medium
    class E3 low
    class E4 unverifiable
```

---

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 编排框架 | **LangGraph** ≥0.2.0 | 有向图状态机，支持条件路由、并行扇出、重试 |
| LLM 接口 | **LangChain** | 统一调用 Claude / GPT-4 |
| 状态管理 | **TypedDict + Annotated** | 类型安全 + 列表累积合并 |
| 数据源 | **ClinicalTrials.gov API** | REST API，全球临床试验注册库 |
| 数据源 | **PubMed E-utilities** | NCBI 官方 API，3600万+ 医学论文 |
| 网络 | **Proxy 适配** | 支持 SOCKS5/HTTP 代理 |

---

## 🚀 未来升级路线图

```mermaid
graph TB
    subgraph CURRENT["✅ 当前版本 v1.0"]
        V1A["7节点 DAG 流水线"]
        V1B["ClinicalTrials + PubMed 双源"]
        V1C["质量关卡 (≤3次重试)"]
        V1D["证据四级分级"]
        V1E["Markdown 报告输出"]
    end

    subgraph PHASE2["🔜 Phase 2: 数据源扩展"]
        V2A["+ FDA FAERS<br/><i>药物不良事件报告</i>"]
        V2B["+ WHO ICTRP<br/><i>国际临床试验注册</i>"]
        V2C["+ 专利数据库<br/><i>Google Patents API</i>"]
        V2D["+ 药物审批数据<br/><i>FDA Orange Book</i>"]
    end

    subgraph PHASE3["🔮 Phase 3: 智能升级"]
        V3A["竞品自动对标<br/><i>同靶点/同适应症药物比较</i>"]
        V3B["市场规模估算<br/><i>患者人群 × 定价模型</i>"]
        V3C["风险量化评分<br/><i>多维度加权评分卡</i>"]
        V3D["时间线预测<br/><i>基于历史数据的上市概率</i>"]
    end

    subgraph PHASE4["💎 Phase 4: 产品化"]
        V4A["Web UI 仪表盘<br/><i>交互式报告浏览</i>"]
        V4B["批量管线扫描<br/><i>一键评估投资组合</i>"]
        V4C["实时监控告警<br/><i>临床试验状态变更推送</i>"]
        V4D["多语言报告<br/><i>中英文自动切换</i>"]
    end

    CURRENT --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4

    classDef current fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    classDef phase2 fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    classDef phase3 fill:#e1bee7,stroke:#7b1fa2,stroke-width:2px
    classDef phase4 fill:#fff9c4,stroke:#f9a825,stroke-width:2px

    class V1A,V1B,V1C,V1D,V1E current
    class V2A,V2B,V2C,V2D phase2
    class V3A,V3B,V3C,V3D phase3
    class V4A,V4B,V4C,V4D phase4
```

---

## 行业迁移能力

> 同一套 DAG 编排 + 质量关卡 + 证据分级架构，可迁移至：

| 目标行业 | 数据源替换 | 应用场景 |
|----------|-----------|---------|
| **法律尽调** | 裁判文书网 + 企查查 | 诉讼风险评估、合规审查 |
| **专利分析** | Google Patents + WIPO | 技术自由度分析、侵权风险 |
| **竞品调研** | Crunchbase + SimilarWeb | 市场格局、融资动态 |
| **供应链审计** | 海关数据 + 企业信用 | 供应商风险评估 |