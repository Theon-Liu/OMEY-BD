# Claude 医药投研系统 - 完整工程目录结构

基于 ChatGPT 对话中的 Prompt Factory 架构设计

```
pharma_dd_system/
│
├── README.md                           # 项目说明
├── CLAUDE.md                           # Claude 系统指令（自动加载）
│
├── config/                             # 配置文件
│   ├── system_prompt.md                # 主系统提示词
│   ├── mcp_config.json                 # MCP 服务器配置
│   └── env.yaml                        # 环境变量
│
├── knowledge_vault/                    # RAG 知识库（核心资产）
│   ├── index.yaml                      # 知识库索引
│   │
│   ├── rules/                          # 硬规则（系统护栏）
│   │   ├── immunology_dd_rules.yaml    # 免疫领域尽调规则
│   │   ├── oncology_dd_rules.yaml      # 肿瘤领域尽调规则
│   │   ├── sponsor_dd_rules.yaml       # Sponsor 尽调规则
│   │   └── clinical_evidence_rules.yaml # 临床证据权重规则
│   │
│   ├── playbooks/                      # 行业方法论（软知识）
│   │   ├── immunology/
│   │   │   ├── ra_competition.md       # RA 竞争格局方法论
│   │   │   ├── csu_market.md           # CSU 市场分析
│   │   │   └── jak_safety.md           # JAK 安全性历史
│   │   ├── oncology/
│   │   │   ├── adc_competition.md      # ADC 竞争格局
│   │   │   └── bispecific_playbook.md  # 双抗方法论
│   │   └── general/
│   │       ├── license_in_strategy.md  # License-in 策略
│   │       └── valuation_framework.md  # 估值框架
│   │
│   ├── cases/                          # 项目复盘资产
│   │   ├── TLL-018/
│   │   │   ├── summary.md              # 项目摘要
│   │   │   ├── mistakes.md             # 踩坑记录
│   │   │   └── ic_outcome.md           # 投委会结果
│   │   └── failed_deals/
│   │       └── lessons_learned.md      # 失败案例教训
│   │
│   ├── benchmarks/                     # 对标基准
│   │   ├── ra_standard_of_care.md      # RA 标准治疗
│   │   ├── pricing_reference.md        # 定价参考
│   │   └── deal_comps.md               # 交易对标
│   │
│   ├── datasets/                       # 结构化数据
│   │   ├── ra_pipeline_snapshot.yaml   # RA 管线快照
│   │   ├── csu_pipeline_snapshot.yaml  # CSU 管线快照
│   │   └── historical_deals.csv        # 历史交易数据
│   │
│   ├── templates/                      # 输出模板
│   │   ├── ic_memo_template.md         # 投委会备忘录
│   │   ├── competition_matrix.md       # 竞争格局矩阵
│   │   ├── sponsor_dd_checklist.md     # Sponsor DD 清单
│   │   └── ppt_outline.md              # PPT 大纲模板
│   │
│   └── glossary/                       # 统一术语
│       ├── endpoints.md                # 临床终点术语
│       ├── regulatory_terms.md         # 监管术语
│       └── mechanism_alias.yaml        # 机制别名映射
│
├── prompts/                            # Prompt 工厂
│   ├── factory/
│   │   ├── pipeline_eval_factory.md    # 管线评估工厂
│   │   ├── competition_scan_factory.md # 竞争格局扫描工厂
│   │   └── ic_memo_factory.md          # IC Memo 生成工厂
│   │
│   ├── states/                         # 状态机定义
│   │   ├── state1_intake.md            # STATE 1: 需求收集
│   │   ├── state2_production.md        # STATE 2: 生产执行
│   │   ├── state3_qa.md                # STATE 3: 质量门禁
│   │   └── state4_upgrade.md           # STATE 4: 模板升级
│   │
│   └── roles/                          # 角色定义
│       ├── analyst.md                  # 分析师角色
│       ├── reviewer.md                 # 审校者角色
│       └── editor.md                   # 总编角色
│
├── scripts/                            # 自动化脚本
│   ├── data_fetch/
│   │   ├── clinicaltrials_scraper.py   # ClinicalTrials.gov 抓取
│   │   ├── pubmed_search.py            # PubMed 搜索
│   │   └── pharma_cube_login.py        # 医药魔方自动化
│   │
│   ├── data_process/
│   │   ├── pipeline_parser.py          # 管线数据解析
│   │   └── evidence_grader.py          # 证据等级评估
│   │
│   └── output/
│       ├── memo_generator.py           # Memo 生成器
│       └── ppt_exporter.py             # PPT 导出
│
├── mcp_servers/                        # MCP 服务器配置
│   ├── playwright/                     # 浏览器自动化
│   │   └── config.json
│   ├── filesystem/                     # 文件系统访问
│   │   └── config.json
│   └── custom/                         # 自定义 MCP
│       └── pharma_data_api/
│           └── server.py
│
├── agents/                             # Agent 定义
│   ├── competition_scanner.md          # 竞争格局扫描 Agent
│   ├── sponsor_investigator.md         # Sponsor 调查 Agent
│   ├── clinical_validator.md           # 临床数据验证 Agent
│   └── red_team_reviewer.md            # 红队审稿 Agent
│
├── workflows/                          # 工作流定义
│   ├── pipeline_evaluation.yaml        # 管线评估完整流程
│   ├── competition_analysis.yaml       # 竞争格局分析流程
│   └── ic_preparation.yaml             # 投委会准备流程
│
├── outputs/                            # 输出目录（按项目组织）
│   └── {project_name}/                 # 项目子目录（与inputs对应）
│       ├── {asset}_evaluation_report.md
│       ├── {asset}_state2_data.md
│       ├── {asset}_state2_harvest_summary.md
│       ├── {asset}_state3_normalized.json
│       ├── {asset}_state4_benchmark.md
│       └── ic_report_{asset}_{date}.md
│
└── logs/                               # 日志
    ├── execution.log                   # 执行日志
    └── audit.log                       # 审计日志
```

## 核心文件说明

| 目录/文件 | 用途 |
|-----------|------|
| `CLAUDE.md` | Claude 自动加载的系统指令 |
| `knowledge_vault/` | RAG 知识库，存放所有可检索资产 |
| `prompts/factory/` | Prompt 工厂模板，状态机驱动 |
| `scripts/` | Python 自动化脚本 |
| `mcp_servers/` | MCP 服务器配置 |
| `agents/` | 专用 Agent 定义 |
| `workflows/` | 完整工作流编排 |
