# 对话深度分析：你需要 Claude 帮你做什么

## 一、你的身份与背景

**角色**：医药投研人员（买方视角，License-in）
**工作内容**：评估管线资产价值，为投委会提供决策支持
**资源**：
- 付费数据源：医药魔方
- 公开数据源：PubMed、ClinicalTrials.gov、公司公告

---

## 二、核心痛点（ChatGPT 无法解决的问题）

### 1. 数据获取能力缺失
> "你现在 STATE 2.1 有联网搜集公开数据的功能么？2.1 版本最重要的迭代是通过公开网络的数据 double check 材料，但 STATE 2.1 看起来并没有做这件事"

**问题**：ChatGPT 无法：
- 实时搜索 PubMed、ClinicalTrials.gov
- 抓取竞争对手管线进度
- 交叉验证卖方材料的真实性

### 2. 竞争格局分析不完整
> "目前收集的数据缺少竞争对手进度的收集，你应该结合 pubmed，clinical trial 等数据库搜索 RA 及 CSU 适应症所有在研管线的情况以及临床数据"

**问题**：AI 只给"代表性竞品"，而非全赛道扫描

### 3. 行业 Know-how 无法固化
> "我有输入过一些你之前出现的问题，这些问题就是我们行业的 know-how，怎么把这些问题集成到这个系统中"

**问题**：每次对话都要重新教 AI 行业规则

---

## 三、你想要构建的系统

### Pipeline Evaluation Factory（管线评估工厂）

**状态机流程**：
```
STATE 1: 需求收集
  ↓
STATE 2: 生产执行（数据收集 + 分析）
  ↓
STATE 2.1: 增强版（竞争格局 + Sponsor 尽调 + 公开信息交叉验证）
  ↓
STATE 3: 质量门禁（红队审稿）
  ↓
STATE 4: 模板升级与资产沉淀
```

### 核心能力需求

| 能力 | ChatGPT | Claude + MCP |
|------|---------|--------------|
| 联网搜索 | ❌ 有限 | ✅ WebSearch/WebFetch |
| 数据库查询 | ❌ | ✅ 可接入 API |
| 文件处理 | ❌ | ✅ 读取附件 |
| 批量抓取 | ❌ | ✅ Playwright MCP |
| 知识库 | ❌ | ✅ RAG 目录结构 |
| 规则固化 | ❌ | ✅ CLAUDE.md + Rules |

---

## 四、具体任务清单

### 任务 1：管线竞争格局分析
**输入**：
- 靶点：如 JAK1/TYK2、EGFR/HER2
- 适应症：如 RA、CSU
- 卖方材料（PDF/PPT）

**输出**：
- 全赛道 Phase II/III 管线扫描
- 机制分类
- 时间线对比
- First mover 验证

**数据源**：
- ClinicalTrials.gov
- PubMed
- 医药魔方

### 任务 2：Sponsor 尽调
**检查项**：
- 融资历史
- 既往 BD 历史（License-out 记录）
- 研发团队方向
- 监管记录

**风险标记**：
- 单资产公司
- 无 out-license 经验
- 频繁转型

### 任务 3：临床数据交叉验证
**原则**：
- 不信卖方 PPT
- 必须用公开数据 double check

**权重体系**：
| 数据来源 | 权重 |
|----------|------|
| RCT + Registry | 高 |
| 同行评审论文 | 中高 |
| Poster | 低 |
| 卖方 Deck | 最低 |

### 任务 4：投委会输出
**交付物**：
- IC Memo（投委会备忘录）
- PPT（投行风格）
- Speaker Notes（演讲稿）

---

## 五、你需要 Claude 帮你构建的系统架构

```
Claude 医药投研系统
├── 数据层（MCP 工具）
│   ├── WebSearch：搜索 PubMed、新闻
│   ├── WebFetch：抓取 ClinicalTrials.gov
│   ├── Playwright：医药魔方自动化
│   └── 文件读取：处理卖方材料
│
├── 知识层（RAG 知识库）
│   ├── rules/：行业尽调规则
│   │   ├── immunology_dd_rules.yml
│   │   └── oncology_dd_rules.yml
│   ├── playbooks/：方法论
│   ├── case_studies/：历史案例
│   ├── benchmarks/：对标基准
│   └── templates/：输出模板
│
├── 流程层（Prompt Factory）
│   ├── STATE 1：需求澄清
│   ├── STATE 2：数据收集 + 分析
│   ├── STATE 3：红队审稿
│   └── STATE 4：资产沉淀
│
└── 输出层
    ├── 竞争格局报告
    ├── Sponsor DD 报告
    ├── IC Memo
    └── 投委会 PPT
```

---

## 六、立即可执行的下一步

### 优先级 1：搭建基础能力
1. 测试 Claude 的 WebSearch 搜索 PubMed/ClinicalTrials
2. 测试 Playwright MCP 登录医药魔方并抓取数据
3. 创建 knowledge_vault 目录结构

### 优先级 2：固化行业规则
1. 将 Immunology DD Rule Pack 写入 CLAUDE.md
2. 创建 Sponsor DD 检查清单
3. 创建临床数据权重规则

### 优先级 3：构建工作流
1. 设计 Pipeline Evaluation 状态机
2. 创建输出模板（IC Memo、PPT 大纲）
3. 测试完整流程

---

## 七、关键问题待确认

1. **医药魔方**：是否需要我帮你自动化登录和数据抓取？
2. **数据范围**：主要关注哪些治疗领域？（免疫/肿瘤/其他）
3. **输出格式**：投委会材料有固定模板吗？
4. **团队协作**：是个人使用还是团队共享知识库？
