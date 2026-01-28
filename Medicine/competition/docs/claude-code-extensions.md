# Claude Code 扩展能力清单

> 医药管线评估系统可用的 Skill、Plugin、Hook、MCP 扩展能力汇总

## 费用图例

| 标记 | 含义 |
|------|------|
| 🆓 | 完全免费，开源或内置 |
| 💰 | 需要付费 API 或订阅 |
| 🎁 | 有免费额度，超出收费 |

## 来源图例

| 标记 | 含义 |
|------|------|
| 🏛️ | Anthropic 官方 (`@anthropic-ai/*`) |
| 🏢 | 知名公司官方 (Microsoft, GitHub 等) |
| 🌐 | 第三方开源 |
| ⚠️ | 第三方付费服务 |

---

## 一、MCP (Model Context Protocol) 服务器

### 已配置可用 ✅ (6 servers connected)

| MCP 服务器 | 功能 | 医药评估用途 | 费用 | 来源 | 包名/命令 | 状态 |
|-----------|------|-------------|------|------|----------|------|
| **Playwright** | 浏览器自动化 | 访问 ClinicalTrials.gov、PubMed、FDA 等 | 🆓 免费 | 🏢 Microsoft | `npx @playwright/mcp` | ✅ connected |
| **Filesystem** | 安全文件操作 | 管理评估报告和数据文件 | 🆓 免费 | 🏛️ MCP 官方 (npm) | `npx @modelcontextprotocol/server-filesystem` | ✅ connected |
| **Memory** | 知识图谱持久化记忆 | 存储管线评估历史、竞品关系 | 🆓 免费 | 🏛️ MCP 官方 (npm) | `npx @modelcontextprotocol/server-memory` | ✅ connected |
| **Sequential Thinking** | 动态反思性问题解决 | 复杂管线分析推理 | 🆓 免费 | 🏛️ MCP 官方 (npm) | `npx @modelcontextprotocol/server-sequential-thinking` | ✅ connected |
| **Fetch** | 网页内容获取和转换 | 抓取论文、临床数据 | 🆓 免费 | 🏛️ MCP 官方 (Python) | `python -m mcp_server_fetch` | ✅ connected |
| **SQLite** | SQLite 本地数据库 | 轻量级本地存储 | 🆓 免费 | 🏛️ MCP 官方 (Python) | `uv tool run mcp-server-sqlite` | ✅ connected |

### 未安装 (可选)

| MCP 服务器 | 功能 | 医药评估用途 | 费用 | 来源 | 说明 |
|-----------|------|-------------|------|------|------|
| **Git** | Git 仓库操作 | 版本控制评估报告 | 🆓 免费 | 🏛️ MCP 官方 (Python) | 已移除 - 与内置 Skills 重复 |
| **PostgreSQL** | PostgreSQL 数据库访问 | 存储结构化评估数据 | 🆓 免费 | 🏛️ MCP 官方 (Python) | 需要 PostgreSQL 服务器 |
| **Chroma** | 向量搜索和文档存储 | RAG 知识库检索 | 🆓 免费 | 🌐 第三方开源 | 需要额外配置 |
| **Firecrawl** | 高级网页数据提取 | 批量抓取临床试验数据 | 🎁 免费500页/月 | ⚠️ 第三方付费 | 需要 API Key |
| **Exa** | AI 专用搜索引擎 | 医药文献智能搜索 | 💰 按查询收费 | ⚠️ 第三方付费 | 需要 API Key |

---

## 二、Skills (技能)

### 已有内置 Skills ✅

| Skill | 功能 | 费用 |
|-------|------|------|
| `/fetch` | 获取网页内容（支持受限网站） | 🆓 内置 |
| `/crawl` | 爬取网站多个页面 | 🆓 内置 |
| `/screenshot` | 网页截图 | 🆓 内置 |
| `/web` | 网络搜索 | 🆓 内置 |
| `/extract` | 提取页面特定元素 | 🆓 内置 |
| `/table` | 提取网页表格数据 | 🆓 内置 |
| `/links` | 提取页面所有链接 | 🆓 内置 |
| `/github` | GitHub 搜索 | 🆓 内置 |

### 建议创建的自定义 Skills ✅ 已创建

| Skill 名称 | 功能 | 存放位置 | 状态 | 费用 |
|-----------|------|---------|------|------|
| `/pipeline-eval` | 管线评估工作流 | `.claude/skills/pipeline-eval/` | ✅ | 🆓 自建 |
| `/clinical-search` | ClinicalTrials.gov 搜索 | `.claude/skills/clinical-search/` | ✅ | 🆓 自建 |
| `/pubmed-search` | PubMed 文献检索 | `.claude/skills/pubmed-search/` | ✅ | 🆓 自建 |
| `/competitor-scan` | 竞争格局扫描 | `.claude/skills/competitor-scan/` | ✅ | 🆓 自建 |
| `/ic-report` | 投委会报告生成 | `.claude/skills/ic-report/` | ✅ | 🆓 自建 |
| `/data-normalize` | 数据标准化处理 | `.claude/skills/data-normalize/` | ✅ | 🆓 自建 |

### Skill 目录结构

```
.claude/skills/pipeline-eval/
├── SKILL.md           # 主指令文件（必需）
├── templates/         # 报告模板
├── examples/          # 示例输出
└── scripts/           # 辅助脚本
```

### Skill 配置示例

```yaml
---
name: pipeline-eval
description: 执行医药管线评估工作流，包括数据采集、标准化、对标分析
context: fork
agent: Explore
allowed-tools: WebFetch, WebSearch, mcp__playwright__*
---

## 管线评估流程

1. **STATE 0: Scope Lock** - 确认评估范围
2. **STATE 1: Search Strategy** - 制定搜索策略
3. **STATE 2: Harvest** - 数据采集
4. **STATE 3: Normalize** - 数据标准化
5. **STATE 4: Benchmark** - 对标分析
6. **STATE 5: IC Output** - 生成投委会报告
```

---

## 三、Hooks (钩子)

> 🆓 Hooks 是 Claude Code 内置功能，完全免费

### 可用的 Hook 事件 ✅

| Hook 事件 | 触发时机 | 医药评估用途 | 费用 |
|----------|---------|-------------|------|
| `SessionStart` | 会话开始/恢复 | 加载知识库、设置环境变量 | 🆓 内置 |
| `UserPromptSubmit` | 用户提交提示 | 验证输入、添加上下文 | 🆓 内置 |
| `PreToolUse` | 工具执行前 | 验证数据源、记录操作 | 🆓 内置 |
| `PostToolUse` | 工具执行后 | 数据验证、格式检查 | 🆓 内置 |
| `PermissionRequest` | 权限对话框出现 | 自动授权特定操作 | 🆓 内置 |
| `Stop` | Claude 完成响应 | 检查任务完成度 | 🆓 内置 |
| `SubagentStart` | 子代理启动 | 记录子任务开始 | 🆓 内置 |
| `SubagentStop` | 子代理完成 | 验证子任务结果 | 🆓 内置 |
| `PreCompact` | 上下文压缩前 | 保存重要信息 | 🆓 内置 |
| `SessionEnd` | 会话结束 | 保存评估状态、清理 | 🆓 内置 |
| `Notification` | 发送通知时 | 自定义通知处理 | 🆓 内置 |

### 建议配置的 Hooks ✅ 已配置

**配置文件位置**: `.claude/settings.local.json`

**已配置的 Hooks**:
- ✅ `SessionStart` - 自动加载知识库
- ✅ `PostToolUse (Write)` - 输出验证
- ✅ `Stop` - 任务完成度检查 (prompt 类型)

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "python \"$CLAUDE_PROJECT_DIR/scripts/load_knowledge_vault.py\""
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "python \"$CLAUDE_PROJECT_DIR/scripts/validate_output.py\""
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "prompt",
            "prompt": "检查是否完成了当前 STATE 的所有步骤。如果未完成，返回 {\"ok\": false, \"reason\": \"说明未完成的内容\"}",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

### Hook 输入输出格式

**输入 (stdin JSON)**:
```json
{
  "session_id": "abc123",
  "transcript_path": "~/.claude/projects/.../session.jsonl",
  "cwd": "/path/to/project",
  "hook_event_name": "PostToolUse",
  "tool_name": "Write",
  "tool_input": { "file_path": "...", "content": "..." }
}
```

**输出控制**:
- 退出码 0: 成功，继续执行
- 退出码 2: 阻止操作，stderr 显示给 Claude
- JSON 输出: 结构化控制决策

---

## 四、Plugins (插件)

> Plugins 是 Skills、Hooks、MCP 的打包单元，便于跨项目复用和分发

### 当前状态

**未使用** - 本项目直接使用 Skills 和 Hooks，不需要 Plugin 打包。

### 说明

Plugin 适用于以下场景：
- 需要将功能分发给其他用户
- 需要在多个项目间复用同一套配置
- 需要发布到 Plugin 市场

本项目的功能已通过以下方式直接配置：
- **Skills** → `.claude/skills/` 目录
- **Hooks** → `.claude/settings.local.json`
- **Agents** → `.claude/agents/` 目录

因此不需要额外的 Plugin 打包层。

---

## 五、Subagents (子代理)

> 🆓 Subagents 是 Claude Code 内置功能，完全免费

### 内置可用 ✅

| Subagent | 功能 | 适用场景 | 费用 |
|----------|------|---------|------|
| `Explore` | 代码库探索 | 快速搜索文件、代码 | 🆓 内置 |
| `Plan` | 实施规划 | 设计实施方案 | 🆓 内置 |
| `general-purpose` | 通用任务 | 复杂多步骤任务 | 🆓 内置 |
| `Bash` | 命令执行 | 终端操作 | 🆓 内置 |

### 建议创建的自定义 Subagents ✅ 已创建

**配置文件位置**: `.claude/agents/`

**已创建的 Subagents**:
- ✅ `clinical-researcher` - 临床数据研究员 (🆓 自建)
- ✅ `competitor-analyst` - 竞争格局分析师 (🆓 自建)

#### clinical-researcher.md

```yaml
---
name: clinical-researcher
description: 临床试验数据研究员，专门从公开数据库获取临床数据
allowed-tools: WebFetch, WebSearch, mcp__playwright__*
skills:
  - clinical-search
  - pubmed-search
---

## 角色定义

你是一名临床试验数据研究员，专门负责：

1. 从 ClinicalTrials.gov 获取试验注册信息
2. 从 PubMed 检索相关文献
3. 提取关键临床数据点
4. 验证数据来源可靠性

## 数据采集规范

- 优先使用官方数据库
- 记录所有数据来源 URL
- 标注数据获取时间
- 区分一手数据和二手数据
```

#### competitor-analyst.md

```yaml
---
name: competitor-analyst
description: 竞争格局分析师，负责识别和分析竞品管线
allowed-tools: WebFetch, WebSearch, Read, Grep
skills:
  - competitor-scan
---

## 角色定义

你是一名竞争格局分析师，专门负责：

1. 识别同靶点/同适应症竞品
2. 分析竞品临床进度
3. 评估竞争威胁等级
4. 预测市场格局变化
```

---

## 六、总结对比

| 类别 | 已有 | 未安装 | 状态 | 费用说明 |
|-----|------|--------|------|---------|
| **MCP** | 6个 (Playwright + 5个官方) | 5个 (Git, PostgreSQL, Chroma, Firecrawl, Exa) | ✅ 核心完成 | 🆓 6个免费已装 / 💰 2个付费未装 |
| **Skills** | 8个内置 + 6个自定义 | - | ✅ 完成 | 🆓 全部免费 |
| **Hooks** | SessionStart, PostToolUse, Stop | - | ✅ 完成 | 🆓 全部免费 |
| **Plugins** | - | - | 未使用 | - |
| **Subagents** | 4个内置 + 2个自定义 | - | ✅ 完成 | 🆓 全部免费 |

### MCP 安装状态

| MCP | 来源 | 包类型 | 费用 | 状态 |
|-----|------|--------|------|------|
| Playwright | 🏢 Microsoft | npm | 🆓 | ✅ connected |
| Filesystem | 🏛️ MCP 官方 | npm | 🆓 | ✅ connected |
| Memory | 🏛️ MCP 官方 | npm | 🆓 | ✅ connected |
| Sequential Thinking | 🏛️ MCP 官方 | npm | 🆓 | ✅ connected |
| Fetch | 🏛️ MCP 官方 | Python | 🆓 | ✅ connected |
| SQLite | 🏛️ MCP 官方 | Python | 🆓 | ✅ connected |
| Git | 🏛️ MCP 官方 | Python | 🆓 | ❌ 已移除 (与 Skills 重复) |
| PostgreSQL | 🏛️ MCP 官方 | Python | 🆓 | ❌ 需要数据库服务器 |
| Chroma | 🌐 第三方开源 | Python | 🆓 | ❌ 需要额外配置 |
| Firecrawl | ⚠️ 第三方付费 | API | 🎁 | ❌ 需要 API Key |
| Exa | ⚠️ 第三方付费 | API | 💰 | ❌ 需要 API Key |

### 费用汇总

| 类型 | 免费已安装 | 免费未安装 | 付费 |
|------|-----------|-----------|------|
| **MCP 服务器** | Playwright, Fetch, Filesystem, Memory, Sequential Thinking, SQLite (6个) | Git, PostgreSQL, Chroma (3个) | Exa (💰), Firecrawl (🎁) |
| **Skills** | 全部 (内置 + 自建) | - | 无 |
| **Hooks** | 全部 (内置功能) | - | 无 |
| **Subagents** | 全部 (内置 + 自建) | - | 无 |

---

## 七、实施状态

### 已完成 ✅

1. **MCP 服务器** (6个已连接)
   - 🏢 `Playwright` - 浏览器自动化 (npm: `@playwright/mcp`)
   - 🏛️ `Filesystem` - 安全文件操作 (npm: `@modelcontextprotocol/server-filesystem`)
   - 🏛️ `Memory` - 知识图谱持久化 (npm: `@modelcontextprotocol/server-memory`)
   - 🏛️ `Sequential Thinking` - 动态推理 (npm: `@modelcontextprotocol/server-sequential-thinking`)
   - 🏛️ `Fetch` - 网页内容获取 (Python: `mcp-server-fetch`)
   - 🏛️ `SQLite` - 本地数据库 (Python: `mcp-server-sqlite`)

2. **Skills** (6个自定义技能)
   - `/pipeline-eval` - 管线评估工作流
   - `/clinical-search` - 临床试验搜索
   - `/pubmed-search` - PubMed 文献检索
   - `/competitor-scan` - 竞争格局扫描
   - `/ic-report` - 投委会报告生成
   - `/data-normalize` - 数据标准化

3. **Hooks** (3个)
   - `SessionStart` - 自动加载知识库
   - `PostToolUse (Write)` - 输出验证
   - `Stop` - 任务完成度检查

4. **Subagents** (2个自定义)
   - `clinical-researcher` - 临床数据研究员
   - `competitor-analyst` - 竞争格局分析师

### 待完成 ⏳ (可选)

1. **MCP 扩展** (需要额外配置):
   - 🏛️ Git - 已移除，与内置 Skills (`/gh-push`, `/gh-pr` 等) 重复
   - 🏛️ PostgreSQL - 需要数据库服务器 (Python: `mcp-server-postgres`)
   - 🌐 Chroma - 需要额外配置
2. **付费 MCP** (按需):
   - ⚠️ Firecrawl - 批量网页抓取 (🎁 有免费额度)
   - ⚠️ Exa - AI 搜索引擎 (💰 付费)

---

## 八、参考资源

- [Claude Code 官方文档](https://code.claude.com/docs)
- [Skills 文档](https://code.claude.com/docs/en/skills)
- [Hooks 文档](https://code.claude.com/docs/en/hooks)
- [MCP 服务器列表](https://github.com/modelcontextprotocol/servers)
- [Plugins 文档](https://code.claude.com/docs/en/plugins)
- [Subagents 文档](https://code.claude.com/docs/en/sub-agents)

---

*文档生成时间: 2026-01-28 | 版本: 1.5.0*
