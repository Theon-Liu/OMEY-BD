# 医药管线 LangGraph 评估系统

基于 [LangGraph](https://github.com/langchain-ai/langgraph) 的医药管线自动化尽调系统。输入卖方材料，自动搜索公开数据验证，输出投委会评估报告。

## 背景

本项目是 `competition/`（prompt 驱动 4 步状态机）的程序化重构。原系统依赖 Claude 在对话中逐步执行，无法独立运行。本版本将核心流程编码为 LangGraph 有向图，实现：

- 可独立运行的 CLI 工具
- 并行搜索（ClinicalTrials.gov + PubMed）
- 自动质量门禁与重试
- 结构化状态管理

## 目录结构

```
competition_langgraph/
├── __init__.py
├── __main__.py              # CLI 入口
├── config.py                # LLM/代理配置（从 .env 加载）
├── state.py                 # PipelineState TypedDict
├── graph.py                 # Graph 构建 + 编译
├── requirements.txt
├── nodes/
│   ├── parse_input.py       # 解析卖方材料 → 结构化字段
│   ├── plan_research.py     # 制定搜索策略
│   ├── search_trials.py     # ClinicalTrials.gov 搜索
│   ├── search_pubmed.py     # PubMed 搜索
│   ├── cross_validate.py    # 卖方 vs 公开数据对比
│   ├── quality_check.py     # 信息完整度门禁
│   └── generate_report.py   # 生成 IC 评估报告
├── tools/
│   └── adapters.py          # 搜索工具适配（代理 + PubMed XML 解析）
├── prompts/
│   └── templates.py         # 各节点 prompt 模板
├── tests/
│   └── test_graph.py        # 单元测试（TLL-018 数据）
└── api_switch/              # API 切换工具（独立）
```

## 安装

```bash
# 使用 conda gen 环境（Python 3.9）
conda activate gen
pip install -r competition_langgraph/requirements.txt
```

## 配置

复制 `.env.example` 为 `.env` 并填写：

```bash
LLM_PROVIDER=anthropic          # anthropic / openai
LLM_MODEL=claude-sonnet-4-20250514
LLM_API_KEY=sk-xxx
LLM_BASE_URL=                   # 可选，用于 NewAPI 等中转
HTTP_PROXY=http://127.0.0.1:10808
```

## 使用

```bash
cd D:\CladueProject\Medicine
python -m competition_langgraph path/to/seller_materials.md
```

输出文件：`{input_stem}_report.md`（与输入文件同目录）

## 流程图

```
输入卖方材料
      │
  [parse_input] 提取结构化字段（靶点、适应症、阶段、疗效数据）
      │
  [plan_research] 根据适应症/靶点决定搜索策略
      │
  ┌───┴───┐
  │ 并行   │
  │search_ │search_
  │trials  │pubmed
  └───┬───┘
      │
  [cross_validate] 对比卖方声称 vs 公开数据，标记矛盾/缺失
      │
  [quality_check] 信息够不够？
  ├── 不够 + retry < 3 → 回到 plan_research
  └── 够了 或 retry ≥ 3 ↓
  [generate_report] 输出 IC 评估报告（Markdown）
```

## 测试

```bash
cd D:\CladueProject\Medicine
python -m pytest competition_langgraph/tests/ -v
```

4 个测试用例：
- `TestParseInput` - 卖方材料解析（mock LLM）
- `TestQualityCheck` - 重试上限强制出报告
- `TestAdapters` - PubMed XML 解析
- `TestStateSchema` - State 字段覆盖 TLL-018 参考数据

## 依赖

- langgraph >= 0.2.0
- langchain-openai >= 0.2.0
- langchain-anthropic >= 0.3.0
- langchain-core >= 0.3.0
- pyyaml, python-dotenv, requests

## 与 competition/ 的关系

本项目依赖 `competition/` 目录中的知识库文件：

| 文件 | 用途 |
|------|------|
| `knowledge_vault/rules/clinical_evidence_rules.yaml` | 证据权重规则 |
| `knowledge_vault/templates/ic_memo_template.md` | IC 报告模板 |
| `outputs/TLL-018/` | 测试参考数据 |

两个目录必须保持同级关系：
```
Medicine/
├── competition/              # 原始 prompt 驱动版本
└── competition_langgraph/    # LangGraph 版本（本项目）
```
