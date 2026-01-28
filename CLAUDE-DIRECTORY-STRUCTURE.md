# Claude 目录结构文档

## 概述

本文档描述 Claude Code 相关的目录结构，包括全局配置目录和项目目录。

---

## 1. 全局配置目录

**路径**: `C:\Users\Theon\.claude\`

此目录存储 Claude Code 的全局配置、命令、脚本和插件。

```
~/.claude/
├── CLAUDE.md                 # 全局指令文件（所有项目通用）
├── settings.json             # 全局设置（模型选择等）
├── settings.local.json       # 本地设置（MCP 服务器配置）
├── .credentials.json         # 认证凭据
├── history.jsonl             # 会话历史记录
├── stats-cache.json          # 统计缓存
│
├── commands/                 # 自定义 Skill 命令
│   ├── gh-pr.md             # 创建 Pull Request
│   ├── gh-push.md           # 快速提交推送
│   ├── gh-status.md         # 查看仓库状态
│   ├── gh-sync.md           # 同步远程仓库
│   ├── github.md            # 搜索 GitHub
│   ├── n8n-*.md             # n8n 相关命令 (8个)
│   ├── docker-status.md     # Docker 状态
│   ├── logs.md              # 查看日志
│   ├── restart.md           # 重启容器
│   ├── deploy.md            # 部署项目
│   ├── fetch.md             # 获取网页
│   ├── crawl.md             # 爬取网站
│   ├── screenshot.md        # 网页截图
│   └── ...                  # 其他命令 (共40个)
│
├── scripts/                  # Python 工具脚本
│   ├── init-project.ps1     # 项目初始化脚本
│   ├── excel/               # Excel 处理
│   │   ├── read_excel.py
│   │   ├── write_excel.py
│   │   └── merge_excel.py
│   ├── pdf/                 # PDF 处理
│   │   ├── read_pdf.py
│   │   └── merge_pdf.py
│   ├── data/                # 数据转换
│   │   ├── json_to_csv.py
│   │   ├── csv_to_json.py
│   │   └── excel_to_json.py
│   ├── convert/             # 格式转换
│   │   ├── md_to_pdf.py
│   │   └── md_to_html.py
│   └── utils/               # 工具脚本
│       ├── download.py
│       ├── encode.py
│       ├── read_docx.py
│       └── batch_rename.py
│
├── plugins/                  # 插件系统
│   ├── known_marketplaces.json
│   └── marketplaces/        # 插件市场
│       └── claude-plugins-official/  # 官方插件
│
├── projects/                 # 项目配置缓存
├── plans/                    # 计划文件
├── tasks/                    # 任务文件
├── todos/                    # TODO 文件
├── cache/                    # 缓存
├── paste-cache/              # 粘贴缓存
├── file-history/             # 文件历史
├── shell-snapshots/          # Shell 快照
├── debug/                    # 调试信息
├── telemetry/                # 遥测数据
├── statsig/                  # 统计数据
└── templates/                # 项目模板
```

---

## 2. 项目目录

**路径**: `C:\Users\Theon\Documents\CladueProject\`

**GitHub**: https://github.com/Theon-Liu/CladueProject.git

此目录是 Claude 相关项目的工作空间，已与 GitHub 同步。

```
CladueProject/
├── .git/                     # Git 版本控制
├── .gitignore                # Git 忽略规则
├── init-project.bat          # 项目初始化批处理
├── CLAUDE-DIRECTORY-STRUCTURE.md  # 本文档
│
├── github/                   # GitHub 同步的配置备份
│   ├── .claude/
│   │   ├── export-sessions.ps1    # 会话导出脚本
│   │   └── settings.local.json    # MCP 配置备份
│   └── .claude-sessions/          # 会话记录
│
├── AIParadigm/               # AI 范式项目
├── ClaudeEnv/                # Claude 环境配置
├── Crawling/                 # 爬虫项目
├── crypyto/                  # 加密货币相关
├── Education/                # 教育项目
├── Media/                    # 媒体处理
├── Medicine/                 # 医疗项目
├── PersonalResume/           # 个人简历
├── ShopingAgent/             # 购物代理
└── ZhaoPin/                  # 招聘相关
```

---

## 3. 关键文件说明

### 3.1 全局指令文件 (CLAUDE.md)

**路径**: `~/.claude/CLAUDE.md`

定义 Claude Code 的全局行为规则，包括：
- 工作约束（文件行数限制、任务跟踪）
- 环境信息（系统、Python、Node.js）
- 交流偏好（中文、详细解释）
- 可用脚本库

### 3.2 设置文件

| 文件 | 作用 |
|------|------|
| `settings.json` | 全局设置（模型选择） |
| `settings.local.json` | MCP 服务器配置（Playwright、Memory 等） |

### 3.3 Skill 命令

位于 `~/.claude/commands/`，可通过 `/命令名` 调用：

| 分类 | 命令 |
|------|------|
| **GitHub** | `/gh-status`, `/gh-sync`, `/gh-push`, `/gh-pr`, `/github` |
| **n8n** | `/n8n-check`, `/n8n-logs`, `/n8n-backup`, `/n8n-workflow` 等 |
| **Docker** | `/docker-status`, `/logs`, `/restart`, `/deploy` |
| **Web** | `/fetch`, `/crawl`, `/screenshot`, `/extract`, `/links` |
| **开发** | `/search`, `/todo`, `/deps`, `/clean`, `/env` |

---

## 4. 使用说明

### 快速命令

```bash
# 查看 GitHub 状态
/gh-status

# 提交并推送
/gh-push 提交说明

# 同步仓库
/gh-sync

# 查看 n8n 日志
/n8n-logs
```

### 脚本调用

```bash
# 读取 Excel
python ~/.claude/scripts/excel/read_excel.py file.xlsx

# Markdown 转 PDF
python ~/.claude/scripts/convert/md_to_pdf.py input.md
```

---

*文档生成时间: 2026-01-28*
