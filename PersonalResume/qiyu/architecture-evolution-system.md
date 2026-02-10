# AI 驱动的个人进化系统 — 架构图

> AI-Powered Personal Evolution System

---

## 系统架构总览

```mermaid
graph TB
    subgraph USER["👤 用户交互层"]
        U1["💬 自然语言对话<br/><i>Claude Code CLI</i>"]
        U2["🎙️ 录音输入<br/><i>会议/谈判录音</i>"]
        U3["📝 命令触发<br/><i>/me-update /recording /knowledge</i>"]
    end

    subgraph BRAIN["🧠 AI 认知引擎"]
        direction TB
        BR1["🔍 信息识别<br/><i>从对话中被动捕获信息</i>"]
        BR2["🏷️ 语义分类<br/><i>自动判断信息归属维度</i>"]
        BR3["🤖 成长教练<br/><i>模式识别 + 盲点提醒</i>"]
        BR4["📊 关系分析<br/><i>人物画像 + 沟通风格建模</i>"]
    end

    subgraph STORAGE["💾 知识存储层"]
        direction TB
        subgraph ME["📁 me/ — 个人档案"]
            M1["PROFILE.md<br/><i>身份·技能·目标 (v7)</i>"]
            M2["patterns.md<br/><i>72条行为/思维模式</i>"]
            M3["growth.md<br/><i>局限性·洞察·进步</i>"]
            M4["observations.md<br/><i>观察缓冲区 (80+条)</i>"]
            M5["projects.md<br/><i>项目进展总览</i>"]
            M6["timeline/<br/><i>按月时间线</i>"]
        end

        subgraph PEOPLE["📁 people/ — 人物画像库"]
            P1["7个人物档案<br/><i>沟通风格·决策模式·核心诉求</i>"]
            P2["relationships.md<br/><i>关系网络拓扑</i>"]
        end

        subgraph KNOWLEDGE["📁 knowledge/ — 知识库"]
            K1["ai-career/ (11条)<br/><i>Agent·算法定位·行业趋势</i>"]
            K2["medicine/ (2条)<br/><i>AI+CRO·DIP分析</i>"]
            K3["tech/ (2条)<br/><i>逆向工程·OCR方案</i>"]
            K4["ecommerce/ (22条)<br/><i>爬虫踩坑经验</i>"]
        end
    end

    subgraph SEARCH["🔎 向量搜索引擎"]
        S1["sentence-transformers<br/><i>all-MiniLM-L6-v2 (384维)</i>"]
        S2["LanceDB<br/><i>向量存储 + Cosine检索</i>"]
        S3["knowledge_db.py<br/><i>index / search / reindex</i>"]
    end

    subgraph AUTO["⚙️ 自动化层"]
        direction LR
        H1["session_start.py<br/><i>会话计时</i>"]
        H2["notify_hook.py<br/><i>微信推送通知</i>"]
        H3["search_fallback.py<br/><i>搜索策略降级</i>"]
    end

    subgraph RULES["📐 规则引擎"]
        R1["rules/ 模块化配置<br/><i>7个规则文件·按需加载</i>"]
    end

    U1 --> BR1
    U2 --> BR1
    U3 --> BR2
    BR1 --> BR2
    BR2 --> M4
    BR3 --> M3
    BR4 --> P1
    M4 -->|"/me-update 确认"| M1
    M4 -->|"模式识别"| M2
    KNOWLEDGE --> S1
    S1 --> S2
    S2 --> S3
    BR1 -.-> S3
    AUTO -.-> U1
    RULES -.-> BRAIN

    classDef user fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef brain fill:#fce4ec,stroke:#c62828,stroke-width:2px
    classDef storage fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef search fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef auto fill:#fff3e0,stroke:#ef6c00,stroke-width:2px

    class U1,U2,U3 user
    class BR1,BR2,BR3,BR4 brain
    class M1,M2,M3,M4,M5,M6,P1,P2,K1,K2,K3,K4 storage
    class S1,S2,S3 search
    class H1,H2,H3 auto
```

---

## 信息生命周期 — 从观察到知识

```mermaid
flowchart LR
    subgraph CAPTURE["📡 信息捕获"]
        C1["对话中被动识别"]
        C2["录音转录提取"]
        C3["用户主动输入"]
    end

    subgraph BUFFER["🔄 缓冲验证"]
        B1["observations.md<br/><i>待确认缓冲区</i>"]
    end

    subgraph CONFIRM["✅ 确认归档"]
        direction TB
        D1["PROFILE.md<br/><i>身份信息更新</i>"]
        D2["patterns.md<br/><i>新模式记录</i>"]
        D3["people/xxx.md<br/><i>人物画像更新</i>"]
        D4["knowledge/xxx.md<br/><i>知识条目入库</i>"]
        D5["timeline/YYYY-MM.md<br/><i>时间线记录</i>"]
    end

    subgraph INDEX["🔎 索引更新"]
        I1["knowledge_db.py index<br/><i>向量化 + 入库</i>"]
    end

    C1 --> B1
    C2 --> B1
    C3 --> B1
    B1 -->|"/me-update"| D1
    B1 -->|"模式匹配"| D2
    B1 -->|"人物相关"| D3
    B1 -->|"/knowledge"| D4
    B1 -->|"事件记录"| D5
    D4 --> I1

    style CAPTURE fill:#e3f2fd,stroke:#1565c0
    style BUFFER fill:#fff9c4,stroke:#f9a825
    style CONFIRM fill:#e8f5e9,stroke:#2e7d32
    style INDEX fill:#f3e5f5,stroke:#7b1fa2
```

---

## 向量语义搜索流程

```mermaid
flowchart TB
    Q["用户查询<br/>'如何提升转化率'"] --> EMB["Embedding 编码<br/><i>sentence-transformers</i><br/>文本 → 384维向量"]
    EMB --> SEARCH["Cosine 相似度检索<br/><i>LanceDB</i>"]
    SEARCH --> TOP["Top-K 结果排序"]

    subgraph RESULTS["📋 返回结果"]
        R1["🟢 0.89 — CTR预估方法论<br/><i>ai-career/llm-vs-recsys.md</i>"]
        R2["🟢 0.85 — 电商AI分析<br/><i>ai-career/ecommerce-ai-analysis.md</i>"]
        R3["🟡 0.78 — A/B测试经验<br/><i>ecommerce/youwang-scraper.md</i>"]
        R4["🟡 0.72 — 多目标优化<br/><i>ai-career/agent-tech-stack.md</i>"]
    end

    TOP --> RESULTS

    style Q fill:#e3f2fd,stroke:#1565c0
    style EMB fill:#fff3e0,stroke:#ef6c00
    style SEARCH fill:#f3e5f5,stroke:#7b1fa2
    style RESULTS fill:#e8f5e9,stroke:#2e7d32
```

---

## 当前系统数据规模

| 维度 | 数量 | 说明 |
|------|------|------|
| 知识条目 | **38 条** | 覆盖 4 大领域 |
| 人物画像 | **7 人** | 含沟通风格、决策模式分析 |
| 行为模式 | **72 条** | 持续追踪的思维/行为模式 |
| 已确认观察 | **80+ 条** | 从对话中提取并确认的信息 |
| 时间线 | **4 个月** | 2025-11 至 2026-02 |
| 项目追踪 | **15 个** | 自有 + 帮人 + 创业方向 |
| 向量维度 | **384 维** | sentence-transformers 编码 |

---

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| AI 引擎 | **Claude Opus 4** | 信息识别、语义分类、成长教练 |
| 向量编码 | **sentence-transformers** | all-MiniLM-L6-v2, 384维 |
| 向量数据库 | **LanceDB** | 轻量级、无服务器、Cosine检索 |
| 知识管理 | **Obsidian** | 双向链接、图谱可视化 |
| 自动化 | **Claude Code Hooks** | 事件驱动的自动化钩子 |
| 通知 | **Server酱** | 微信推送通知 |
| 版本控制 | **Git** | 全量版本追踪 |

---

## 🚀 未来升级路线图

```mermaid
graph TB
    subgraph V1["✅ 当前版本 v1.0"]
        V1A["Markdown 文件存储"]
        V1B["LanceDB 向量搜索"]
        V1C["7人物画像"]
        V1D["38条知识 / 72条模式"]
        V1E["CLI 交互"]
        V1F["Hook 自动化通知"]
    end

    subgraph V2["🔜 Phase 2: 智能增强"]
        V2A["🧠 自动知识关联<br/><i>跨领域知识图谱自动构建</i>"]
        V2B["📈 成长趋势分析<br/><i>模式变化的时序可视化</i>"]
        V2C["🎯 目标追踪系统<br/><i>OKR + AI 进度评估</i>"]
        V2D["🔔 主动推送洞察<br/><i>定期生成个人发展报告</i>"]
    end

    subgraph V3["🔮 Phase 3: 多模态扩展"]
        V3A["🎙️ 实时录音分析<br/><i>会议中实时提取关键信息</i>"]
        V3B["📸 图片/截图理解<br/><i>多模态信息入库</i>"]
        V3C["🌐 Web 信息监控<br/><i>关注领域的自动追踪</i>"]
        V3D["📱 移动端接入<br/><i>随时随地查询和记录</i>"]
    end

    subgraph V4["💎 Phase 4: 产品化"]
        V4A["👥 多用户版本<br/><i>企业知识管理系统</i>"]
        V4B["🏢 团队协作<br/><i>共享知识库 + 权限管理</i>"]
        V4C["📊 管理者仪表盘<br/><i>团队能力画像 + 成长追踪</i>"]
        V4D["🤝 CRM 集成<br/><i>客户画像 + 沟通策略建议</i>"]
    end

    V1 --> V2
    V2 --> V3
    V3 --> V4

    classDef current fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
    classDef phase2 fill:#bbdefb,stroke:#1565c0,stroke-width:2px
    classDef phase3 fill:#e1bee7,stroke:#7b1fa2,stroke-width:2px
    classDef phase4 fill:#fff9c4,stroke:#f9a825,stroke-width:2px

    class V1A,V1B,V1C,V1D,V1E,V1F current
    class V2A,V2B,V2C,V2D phase2
    class V3A,V3B,V3C,V3D phase3
    class V4A,V4B,V4C,V4D phase4
```

---

## 产品化路径 — 从个人工具到企业产品

| 个人版功能 | 企业版对应 | 目标客户 |
|-----------|-----------|---------|
| 个人知识库 | 企业知识管理平台 | 咨询公司、律所、投资机构 |
| 人物画像 | 客户关系管理 (AI-CRM) | 销售团队、BD团队 |
| 成长教练 | 员工能力评估系统 | HR、培训部门 |
| 行为模式追踪 | 团队协作优化 | 管理层 |
| 语义搜索 | 企业内部搜索引擎 | 全员 |