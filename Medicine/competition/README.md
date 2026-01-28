# Competition Intelligence Factory
# 医药投研竞争情报系统

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Updated](https://img.shields.io/badge/updated-2026--01--27-green)

## 项目简介

基于 Claude Code 的医药投研竞争情报系统，专为 License-in 买方设计。

**核心功能**：
- 竞争格局全量扫描（不接受"代表性竞品"）
- 临床数据多源验证
- Sponsor 尽职调查
- 投委会（IC）材料自动生成

---

## 系统架构

```
┌───────────────────────────────────────────────────────────────────────────┐
│                    Competition Intelligence Factory                        │
├───────────────────────────────────────────────────────────────────────────┤
│  STATE 0 → STATE 1 → STATE 1.5 → STATE 2 → STATE 3 → STATE 4 → STATE 5   │
│  范围锁定   搜索策略   指标校准    数据收割   标准化    对标分析   IC输出   │
│                          ↓                                                 │
│                    动态调整指标收集清单                                     │
│                              ↓                                             │
│                           QA 质量门                                        │
├───────────────────────────────────────────────────────────────────────────┤
│  knowledge_vault/  ←  规则约束 + 方法论 + 案例库                           │
└───────────────────────────────────────────────────────────────────────────┘
```

---

## 目录结构详解

```
competition/
│
├── prompts/                        # 状态机提示词（核心）
│   ├── 00_system_os.md            # 母系统 - 定义模块、状态机、工具
│   ├── 10_state0_scope_lock.md    # STATE 0: 锁定评估范围
│   ├── 20_state1_search_strategy.md # STATE 1: 制定搜索策略
│   ├── 25_state1.5_endpoint_calibration.md # STATE 1.5: 指标校准
│   ├── 30_state2_harvest_instructions.md # STATE 2: 执行数据收割
│   ├── 40_state3_normalize_rules.md # STATE 3: 数据标准化去重
│   ├── 50_state4_benchmark_prompt.md # STATE 4: 竞品对标分析
│   ├── 60_state5_ic_output_template.md # STATE 5: 生成IC材料
│   ├── 90_qa_checklist.md         # QA: 质量检查清单
│   └── factory/
│       └── pipeline_eval_factory.md # 管线评估工厂模板
│
├── knowledge_vault/                # 知识库（RAG 资产）
│   ├── index.yaml                 # 知识库索引配置
│   │
│   ├── rules/                     # 硬规则（必须遵守）
│   │   ├── domain_rules.yaml      # 总规则配置
│   │   ├── clinical_evidence_rules.yaml # 证据等级规则
│   │   ├── immunology_dd_rules_v1.yaml  # 免疫领域DD规则
│   │   ├── oncology_rules.yaml    # 肿瘤领域规则
│   │   └── sponsor_dd_rules.yaml  # Sponsor尽调规则
│   │
│   ├── playbooks/                 # 方法论（软指导）
│   │   └── immunology/
│   │       ├── ra_competition.md  # RA竞争格局分析方法
│   │       ├── csu_market_dynamics.md # CSU市场动态分析
│   │       └── endpoint_calibration.md # 指标校准方法论
│   │
│   ├── cases/                     # 案例库（经验积累）
│   │   ├── TLL-018.md            # 示例案例分析
│   │   └── failed_deals.md       # 失败交易经验教训
│   │
│   ├── query_packs/               # 预设查询包
│   │   ├── ra_jak_queries.yaml   # RA JAK抑制剂查询
│   │   └── csu_queries.yaml      # CSU查询包
│   │
│   ├── templates/                 # 输出模板
│   │   └── ic_memo_template.md   # IC备忘录模板
│   │
│   ├── glossary/                  # 术语表
│   │   └── endpoints.md          # 临床终点定义
│   │
│   └── datasets/                  # 参考数据集
│       └── ra_jak_phase3_trials.yaml # RA JAK P3试验数据
│
├── agents/                        # Agent 定义
│   └── competition_scanner.md    # 竞争格局扫描Agent
│
├── mcp_server/                    # MCP 服务器（可选自动化）
│   ├── server.py                 # 服务器主文件
│   └── tools/
│       ├── __init__.py
│       ├── clinicaltrials_search.py # CT.gov搜索工具
│       └── pubmed_search.py      # PubMed搜索工具
│
├── pipelines/                     # 执行流水线（可选）
│   └── run_ra_scan.py            # RA扫描脚本
│
├── workflows/                     # 工作流定义
│   └── pipeline_evaluation.yaml  # 管线评估工作流
│
├── data/                          # 数据目录
│   ├── raw/                      # 原始数据
│   └── normalized/               # 标准化数据
│
├── outputs/                       # 输出目录
│   └── {project_name}/           # 按项目组织（与inputs对应）
│       ├── {asset}_evaluation_report.md
│       ├── {asset}_state2_data.md
│       └── {asset}_state2_harvest_summary.md
│
├── tests/                         # 测试
│   └── test_clinicaltrials.py
│
└── CLAUDE.md                      # Claude Code 项目配置
```

---

## 使用方法

### 方式一：对话式执行（推荐）

在 Claude Code 中直接对话，系统会按状态机流程执行：

```
用户: 帮我分析 Upadacitinib 在 RA 适应症的竞争格局

Claude:
1. [STATE 0] 确认范围：Upadacitinib, JAK1, RA, Phase 2/3
2. [STATE 1] 制定搜索策略
3. [STATE 2] 从 ClinicalTrials.gov + PubMed 收集数据
4. [STATE 3] 标准化数据
5. [STATE 4] 对标分析
6. [STATE 5] 生成 IC 报告
7. [QA] 质量检查
```

### 方式二：指定状态执行

```
用户: 执行 STATE 2，收集 CSU BTK 抑制剂的临床试验数据
```

### 方式三：加载特定知识

```
用户: 读取 knowledge_vault/rules/domain_rules.yaml，
      然后按规则分析这个资产
```

---

## 核心原则

### 1. 买方怀疑主义
```yaml
seller_material_weight: low      # 卖方材料权重低
external_validation_required: true  # 必须外部验证
```

### 2. 多源验证
```yaml
minimum_sources:
  - clinicaltrials  # ClinicalTrials.gov
  - pubmed          # PubMed 文献
```

### 3. 证据分级
| 等级 | 来源 | 权重 |
|------|------|------|
| A | RCT + 同行评审发表 | 1.0 |
| B | 单臂研究 / 会议摘要 | 0.6 |
| C | 未注册 / 卖方材料 | 0.3 |
| D | 无法验证 | 0.0 |

### 4. 规则守门
```
Load domain_rules.yaml
Apply rules before STATE 2 production
Block output if violation exists
```

---

## 状态机流程

| 状态 | 名称 | 输入 | 输出 | 通过条件 |
|------|------|------|------|----------|
| 0 | Scope Lock | 用户需求 | 锁定的范围 | 所有参数确认 |
| 1 | Search Strategy | 范围 | 查询语句 | 策略已验证 |
| 2 | Harvest | 查询语句 | 原始数据 | 数据量充足 |
| 3 | Normalize | 原始数据 | 标准化数据 | 去重完成 |
| 4 | Benchmark | 标准化数据 | 对标表格 | 数据支撑充分 |
| 5 | IC Output | 对标结果 | IC报告 | 格式合规 |
| QA | Quality Check | IC报告 | 最终报告 | 所有检查通过 |

---

## 支持的适应症

当前已配置查询包：
- **RA** (类风湿关节炎) - JAK 抑制剂
- **CSU** (慢性自发性荨麻疹) - Anti-IgE, BTK 抑制剂

扩展方法：在 `knowledge_vault/query_packs/` 添加新的查询包。

---

## 文件说明

| 文件类型 | 作用 | 修改频率 |
|----------|------|----------|
| `prompts/*.md` | 定义工作流程 | 低 |
| `rules/*.yaml` | 硬性约束规则 | 低 |
| `playbooks/*.md` | 领域方法论 | 中 |
| `cases/*.md` | 案例积累 | 高（持续添加）|
| `query_packs/*.yaml` | 搜索配置 | 中 |
| `datasets/*.yaml` | 参考数据 | 高 |

---

## 文件调用流程

### 完整流程图

```
用户输入
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ 启动时加载                                                       │
│ ├── prompts/00_system_os.md          # 加载母系统，定义角色      │
│ ├── knowledge_vault/rules/domain_rules.yaml  # 加载总规则       │
│ └── CLAUDE.md                        # 项目配置                  │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 0: Scope Lock                                              │
│ ├── 读取: prompts/10_state0_scope_lock.md                       │
│ ├── 参考: knowledge_vault/glossary/endpoints.md (术语确认)      │
│ └── 输出: 锁定的范围参数                                         │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 1: Search Strategy                                         │
│ ├── 读取: prompts/20_state1_search_strategy.md                  │
│ ├── 加载: knowledge_vault/query_packs/{indication}_queries.yaml │
│ │         (如 ra_jak_queries.yaml 或 csu_queries.yaml)          │
│ ├── 参考: knowledge_vault/playbooks/{area}/{indication}.md      │
│ │         (如 immunology/ra_competition.md)                     │
│ └── 输出: 确认的查询语句                                         │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 2: Harvest (数据收割)                                      │
│ ├── 读取: prompts/30_state2_harvest_instructions.md             │
│ ├── 规则检查: knowledge_vault/rules/domain_rules.yaml           │
│ │   └── 验证 minimum_sources 是否满足                           │
│ ├── 工具调用:                                                    │
│ │   ├── Playwright → ClinicalTrials.gov                         │
│ │   └── WebFetch → PubMed                                       │
│ ├── 写入: data/raw/trials_{timestamp}.json                      │
│ └── 写入: data/raw/publications_{timestamp}.json                │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 3: Normalize (标准化)                                      │
│ ├── 读取: prompts/40_state3_normalize_rules.md                  │
│ ├── 输入: data/raw/*.json                                       │
│ ├── 参考: knowledge_vault/glossary/endpoints.md (终点标准化)    │
│ ├── 去重规则: NCT编号、药物名称、PMID                            │
│ └── 写入: data/normalized/pipeline_{timestamp}.json             │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 4: Benchmark (对标分析)                                    │
│ ├── 读取: prompts/50_state4_benchmark_prompt.md                 │
│ ├── 输入: data/normalized/*.json                                │
│ ├── 规则: knowledge_vault/rules/clinical_evidence_rules.yaml    │
│ │         (证据等级评估)                                         │
│ ├── 参考: knowledge_vault/datasets/*.yaml (历史数据对比)        │
│ ├── 参考: knowledge_vault/cases/*.md (类似案例)                 │
│ └── 输出: 对标表格、竞争定位矩阵                                 │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 5: IC Output (投委会输出)                                  │
│ ├── 读取: prompts/60_state5_ic_output_template.md               │
│ ├── 模板: knowledge_vault/templates/ic_memo_template.md         │
│ ├── 规则: knowledge_vault/rules/sponsor_dd_rules.yaml           │
│ │         (如需 Sponsor 尽调)                                    │
│ └── 写入: outputs/{project_name}/ic_report_{asset}_{date}.md   │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ QA: Quality Assurance                                            │
│ ├── 读取: prompts/90_qa_checklist.md                            │
│ ├── 检查: 数据完整性、准确性、证据质量、格式规范                 │
│ ├── 规则: knowledge_vault/rules/clinical_evidence_rules.yaml    │
│ │         mandatory_validation 部分                              │
│ ├── 通过 → 输出最终报告                                          │
│ └── 不通过 → 返回相应 STATE 修改                                 │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
最终输出: outputs/{project_name}/
```

### 各状态文件调用表

| 状态 | 主提示词 | 规则文件 | 知识文件 | 数据文件 |
|------|----------|----------|----------|----------|
| 启动 | `00_system_os.md` | `domain_rules.yaml` | - | - |
| STATE 0 | `10_state0_scope_lock.md` | - | `glossary/endpoints.md` | - |
| STATE 1 | `20_state1_search_strategy.md` | - | `query_packs/*.yaml`, `playbooks/**/*.md` | - |
| STATE 2 | `30_state2_harvest.md` | `domain_rules.yaml` | - | → `data/raw/` |
| STATE 3 | `40_state3_normalize.md` | - | `glossary/endpoints.md` | `raw/` → `normalized/` |
| STATE 4 | `50_state4_benchmark.md` | `clinical_evidence_rules.yaml` | `datasets/*.yaml`, `cases/*.md` | `normalized/` |
| STATE 5 | `60_state5_ic_output.md` | `sponsor_dd_rules.yaml` | `templates/*.md` | → `outputs/{project}/` |
| QA | `90_qa_checklist.md` | `clinical_evidence_rules.yaml` | - | `outputs/{project}/` |

### Sponsor 尽调流程（可选）

```
触发条件: 用户要求或 IC 材料需要
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ Sponsor DD                                                       │
│ ├── 规则: knowledge_vault/rules/sponsor_dd_rules.yaml           │
│ ├── 检查项:                                                      │
│ │   ├── financing_history (融资历史)                            │
│ │   ├── previous_bd_deals (BD历史)                              │
│ │   ├── regulatory_track_record (监管记录)                      │
│ │   └── management_team (管理团队)                              │
│ ├── 红旗检测: single_asset, no_prior_outlicensing, etc.        │
│ └── 输出: Sponsor 风险评级 + 估值调整建议                        │
└─────────────────────────────────────────────────────────────────┘
```

### 知识库优先级

```
执行时的知识加载顺序:

1. rules/*.yaml        [最高优先级 - 必须遵守]
   └── 违反则阻止输出

2. playbooks/**/*.md   [中等优先级 - 方法指导]
   └── 提供分析框架

3. cases/*.md          [参考优先级 - 经验借鉴]
   └── 避免重复错误

4. datasets/*.yaml     [数据优先级 - 历史对比]
   └── 提供基准数据

5. glossary/*.md       [术语优先级 - 标准化]
   └── 确保术语一致
```

---

## 输入文件管理

### 目录结构

每次分析新管线时，在 `inputs/` 下创建项目子目录：

```
inputs/
├── README.md                    # 输入目录说明
├── _manifest_template.yaml      # 清单模板
│
└── {project_name}/              # 项目目录（按项目创建）
    ├── _manifest.yaml           # 文件清单（必须）
    ├── seller_deck.pdf          # 卖方材料
    ├── term_sheet.pdf           # 交易条款
    ├── phase2_data.xlsx         # 临床数据
    └── ...
```

### 文件清单 (_manifest.yaml)

每个项目必须包含清单文件，说明各文件用途和可信度：

```yaml
project:
  name: "项目名称"
  asset: "资产名称"
  date: "2026-01-27"

files:
  - filename: "seller_deck.pdf"
    type: seller_material        # 文件类型
    trust_level: low             # 可信度
    contains:                    # 包含信息
      - efficacy_claims
      - market_size
    notes: "需外部验证"
```

### 文件类型与可信度

| 类型 | 说明 | 默认可信度 | 处理方式 |
|------|------|------------|----------|
| `seller_material` | 卖方PPT/材料 | **low** | 必须外部验证，不可直接引用 |
| `deal_document` | 交易文件 | medium | 法务复核 |
| `clinical_data` | 临床数据 | medium | 核对 NCT 注册和公开发表 |
| `regulatory_doc` | FDA/EMA 文件 | **high** | 可直接使用 |
| `publication` | 同行评审文献 | **high** | 可直接使用 |
| `competitor_info` | 竞品信息 | varies | 按来源判断 |

### 使用流程

```
1. 创建项目目录
   └── inputs/upadacitinib_ra_2026/

2. 放入文件 + 创建 _manifest.yaml

3. 启动分析
   用户: "分析 inputs/upadacitinib_ra_2026/ 的资料"

4. Claude 处理
   ├── 读取 _manifest.yaml
   ├── 按 trust_level 决定使用方式
   ├── 对 low trust 文件外部验证
   └── 在报告中标注来源和可信度
```

### 重要原则

- **卖方材料 (seller_material) 永远是 low trust**
- **必须在 _manifest.yaml 中声明所有文件**
- **inputs/ 目录已加入 .gitignore，不会泄露**

---

## 注意事项

1. **数据时效性**: 临床试验数据需定期更新
2. **规则优先级**: `rules/` > `playbooks/` > 默认行为
3. **案例积累**: 每次评估后建议更新 `cases/`
4. **隐私安全**: `data/` 和 `outputs/` 已加入 `.gitignore`
