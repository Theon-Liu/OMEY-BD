# 医药管线 LangGraph 评估系统

## 项目定位

基于 LangGraph 的医药管线自动化评估系统，是 `competition/` 项目（prompt 驱动 4 步状态机）的程序化重构版本。通过 7 个节点的有向图实现可独立运行的 agent 流程。

## 运行环境

- **Python**: 3.9+（conda `gen` 环境：`D:\program\Miniconda\envs\gen\python.exe`）
- **注意**: Python 3.14 与 langchain_core 的 Pydantic V1 不兼容，会卡死
- **运行命令**: `cd D:\CladueProject\Medicine && python -m competition_langgraph <input_file>`
- **测试命令**: `cd D:\CladueProject\Medicine && python -m pytest competition_langgraph/tests/ -v`

## 配置

通过项目根目录 `.env` 文件配置（参考 `.env.example`）：

```
LLM_PROVIDER=anthropic|openai
LLM_MODEL=claude-sonnet-4-20250514
LLM_API_KEY=sk-xxx
LLM_BASE_URL=              # 可选，中转地址
HTTP_PROXY=http://127.0.0.1:10808
```

## Graph 流程

```
[parse_input] → [plan_research] → [search_trials ‖ search_pubmed] → [cross_validate] → [quality_check] → [generate_report]
                       ↑                                                                       │
                       └───────────────────── retry (max 3) ──────────────────────────────────┘
```

## 依赖的外部文件（competition/ 目录）

| 文件 | 用途 | 引用位置 |
|------|------|---------|
| `knowledge_vault/rules/clinical_evidence_rules.yaml` | 证据权重规则 | `nodes/cross_validate.py` |
| `knowledge_vault/templates/ic_memo_template.md` | IC 报告模板 | `nodes/generate_report.py` |
| `outputs/TLL-018/TLL-018_state3_normalized.json` | 测试参考数据 | `tests/test_graph.py` |

这些路径通过 `Path(__file__).parent.parent.parent / "competition"` 解析，要求 `competition_langgraph/` 与 `competition/` 同级。

## 节点说明

| 节点 | 文件 | 功能 |
|------|------|------|
| parse_input | `nodes/parse_input.py` | LLM 解析卖方材料 → 结构化字段 |
| plan_research | `nodes/plan_research.py` | LLM 制定搜索策略 |
| search_trials | `nodes/search_trials.py` | ClinicalTrials.gov API 搜索（并行） |
| search_pubmed | `nodes/search_pubmed.py` | PubMed E-utilities 搜索（并行） |
| cross_validate | `nodes/cross_validate.py` | 卖方数据 vs 公开数据对比 |
| quality_check | `nodes/quality_check.py` | 信息完整度门禁，决定 retry/report |
| generate_report | `nodes/generate_report.py` | 生成 IC 评估报告（Markdown） |

## 关键设计

- **并行搜索**: 使用 LangGraph `Send` API 同时执行 clinical_trials 和 pubmed 搜索
- **State 合并**: `trial_results` 和 `pubmed_results` 使用 `Annotated[list[dict], add]` 自动合并并行结果
- **质量门禁**: `quality_check` 节点通过条件边路由，retry < 3 时可回到 plan_research
- **工具适配**: `tools/adapters.py` 封装现有搜索工具，不修改原始代码，加代理和完整 XML 解析

## 开发注意

- 修改 state 字段后需同步更新 `prompts/templates.py` 中的模板
- `api_switch/` 是独立的 API 切换工具，与 pipeline 无关
- 所有 `.py` 文件使用 `from __future__ import annotations` 兼容 Python 3.9
