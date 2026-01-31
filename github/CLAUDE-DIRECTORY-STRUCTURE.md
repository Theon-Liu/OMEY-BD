# Claude 项目目录结构

## 文档说明

**目的**：
1. 记录所有项目和配置的完整目录结构
2. 便于用户理解项目组织方式
3. 换设备恢复时核对文件是否完整，避免遗漏
4. 作为 Claude 的上下文参考，快速定位文件

**维护规则**：
- 添加/删除项目或重要文件后更新此文档
- 每个项目简要说明用途
- 标注需要备份的关键文件

---

## 一、系统配置目录

### ~/.claude/ (C:\Users\{用户名}\.claude)

Claude Code 的系统配置目录，**需要备份**。

```
~/.claude/
├── CLAUDE.md                 # 全局指令文件 [备份]
├── settings.json             # 全局设置
├── settings.local.json       # 本地设置（环境变量、权限）[备份]
├── commands/                 # 自定义 Skill 命令 (38个) [备份]
│   ├── api.md, clean.md, click.md, crawl.md, deploy.md
│   ├── deps.md, docker-status.md, download.md, env.md
│   ├── error.md, extract.md, fetch.md, form.md
│   ├── gh-pr.md, gh-push.md, gh-status.md, gh-sync.md
│   ├── github.md, images.md, links.md, logs.md
│   ├── monitor.md, npm.md, restart.md, screenshot.md
│   ├── search.md, table.md, todo.md, web.md
│   └── n8n-*.md (9个 n8n 相关命令)
├── scripts/                  # Python 工具脚本 (14个) [备份]
│   ├── convert/              # md_to_html.py, md_to_pdf.py
│   ├── data/                 # csv_to_json.py, excel_to_json.py, json_to_csv.py
│   ├── excel/                # merge_excel.py, read_excel.py, write_excel.py
│   ├── pdf/                  # merge_pdf.py, read_pdf.py
│   └── utils/                # batch_rename.py, download.py, encode.py, read_docx.py
├── plugins/                  # 插件目录
│   └── marketplaces/         # 插件市场（含 Playwright MCP 等）
├── cache/                    # 缓存（无需备份）
├── history.jsonl             # 命令历史（无需备份）
├── projects/                 # 项目配置（无需备份）
└── todos/                    # 任务列表（无需备份）
```

---

## 二、项目根目录

### D:\CladueProject\

所有 Claude 项目的根目录，通过 Git 管理。

```
D:\CladueProject\
├── .git/                     # Git 仓库
├── .gitignore                # Git 忽略规则
├── init-project.bat          # 项目初始化脚本
│
├── github/                   # 配置备份仓库 ★
├── AIParadigm/               # AI 范式研究
├── ClaudeEnv/                # Claude 环境配置
├── Crawling/                 # 爬虫项目
├── crypyto/                  # 加密货币相关
├── Education/                # 教育项目
├── Media/                    # 媒体/直播项目
├── Medicine/                 # 医学项目
├── PersonalResume/           # 个人简历
├── ShopingAgent/             # 电商 Agent
└── ZhaoPin/                  # 招聘相关
```

---

## 三、各项目详情

### github/ - 配置备份仓库 ★

**用途**：备份 Claude Code 全局配置，便于换设备恢复

```
github/
├── .claude/                  # 项目级配置
│   └── commands/
│       └── sync-config.md    # /sync-config 命令（同步配置并更新文档）
├── system/                   # 全局配置备份 ★★★
│   ├── CLAUDE.md             # 全局指令文件
│   ├── settings.json         # 全局设置
│   ├── settings.local.json   # 本地设置（环境变量、权限）
│   ├── commands/             # 38 个 Skill 命令
│   ├── scripts/              # 14 个 Python 脚本
│   ├── export-sessions.ps1   # 会话导出脚本
│   └── sync-global-config.ps1  # 同步脚本
├── CLAUDE-DIRECTORY-STRUCTURE.md   # 本文件：目录结构
├── CLAUDE-MIGRATION-GUIDE.md       # 恢复指南
└── skill-list.md             # Skill 命令列表
```

**同步命令**：
- 使用 Skill：`/sync-config`（推荐，会同时更新文档）
- 使用脚本：
```powershell
cd D:\CladueProject\github\system
powershell -ExecutionPolicy Bypass -File sync-global-config.ps1
```

### Medicine/competition/ - 医学竞品分析 ★

**用途**：医学领域竞品分析项目，包含 AI Agent 和数据处理流程

```
Medicine/competition/
├── .claude/                  # 项目级 Claude 配置
├── CLAUDE.md                 # 项目指令
├── agents/                   # AI Agent 定义
├── config/                   # 配置文件
├── data/                     # 数据目录
├── docs/                     # 文档
├── inputs/                   # 输入文件
├── knowledge_vault/          # 知识库
├── mcp_server/               # MCP 服务器
├── outputs/                  # 输出结果
├── pipelines/                # 数据处理流程
├── prompts/                  # Prompt 模板
├── tests/                    # 测试
└── workflows/                # 工作流
```

### Media/live-ai-assistant/ - 直播 AI 助手

**用途**：直播场景的 AI 助手项目

```
Media/live-ai-assistant/
├── .claude/                  # 项目级配置
├── CLAUDE.md
├── backend/                  # 后端代码
├── frontend/                 # 前端代码
├── docs/                     # 文档
└── requirements.txt          # Python 依赖
```

### Media/AIKOL/ - AI KOL 项目

**用途**：AI 意见领袖相关项目

### ShopingAgent/ - 电商 Agent

**用途**：电商自动化工作流

```
ShopingAgent/
├── LiangSanShi/              # 良三十项目
├── N8N/                      # n8n 工作流
│   └── 电商AI工作流-一键安装包-v2.0/
├── TianHuo/                  # 天火项目
└── WorkFlow/                 # 工作流定义
```

### 其他项目

| 项目 | 用途 | 状态 |
|------|------|------|
| AIParadigm/General/ | AI 范式通用研究 | 开发中 |
| ClaudeEnv/ | Claude 环境配置模板 | 维护中 |
| Crawling/medicine/ | 医学数据爬虫 | 开发中 |
| crypyto/ | 加密货币相关 | 待开发 |
| Education/ | 教育项目 | 待开发 |
| PersonalResume/ | 个人简历管理 | 维护中 |
| ZhaoPin/ | 招聘简历筛选 | 使用中 |

---

## 四、文件统计

| 类别 | 数量 | 位置 |
|------|------|------|
| 全局 Skill 命令 | 38 | ~/.claude/commands/ |
| 项目 Skill 命令 | 1 | github/.claude/commands/ |
| Python 脚本 | 14 | ~/.claude/scripts/ |
| 项目目录 | 10 | D:\CladueProject\ |
| 子项目 | 5+ | 各项目内 |

---

## 五、更新记录

| 日期 | 变更 |
|------|------|
| 2026-01-31 | 添加 /sync-config 项目级 Skill，用于同步配置和更新文档 |
| 2026-01-31 | 新增 system/ 目录存放全局配置备份，添加同步脚本 |
| 2026-01-31 | 重构文档，添加说明和目的，完善项目详情 |

---

*此文件应在添加/删除项目或重要文件后更新*
