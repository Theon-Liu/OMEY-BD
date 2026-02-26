# 流程控制规则

- **匹配复杂度**：简单调研/对比类问题直接执行，不要进入 Plan Mode；只有需要写代码的多步骤任务才用 Plan Mode
- **调研优先**：用户明确要求"调研"、"搜索"、"查一下"、"研究一下"时，**必须先执行搜索/调研，禁止基于自身判断跳过**。即使认为答案显而易见，也要先用搜索工具验证再回答。深度调研使用 `/research` skill
- **及时止损**：任何工具连续失败 3 次，停下来向用户说明情况并切换策略，不要默默重试
- **进度透明**：超过 2 分钟未产出结果时，主动告知用户当前状态和遇到的问题

## 通知规则（Hook 自动触发）

通知已通过 `~/.claude/hooks/` 自动触发，无需模型手动调用：

| 事件 | Hook | 触发条件 |
|------|------|---------|
| 会话开始 | `session_start.py` | 记录开始时间戳 |
| 任务完成 | `notify_hook.py` (Stop) | 耗时超过 2 分钟时推送 |
| 命令失败 | `notify_hook.py` (PostToolUseFailure) | 检测到 API 认证/余额错误时推送 |

配置位置：`~/.claude/settings.json` → `hooks` 字段
脚本位置：`~/.claude/hooks/`

## 脚本管理规则

当需要创建 Python 脚本处理文件或数据时：
1. **优先使用现有脚本**：检查 `rules/scripts-index.md` 是否已有合适的脚本
2. **创建到脚本目录**：新脚本必须保存到 `~/.claude/scripts/` 对应子目录
   - Excel 相关 → `~/.claude/scripts/excel/`
   - PDF 相关 → `~/.claude/scripts/pdf/`
   - 数据转换 → `~/.claude/scripts/data/`
   - 格式转换 → `~/.claude/scripts/convert/`
   - 其他工具 → `~/.claude/scripts/utils/`
3. **更新脚本索引**：创建新脚本后，必须更新 `rules/scripts-index.md`
4. **不要创建临时脚本**：禁止在项目目录或临时目录创建一次性脚本

## 信息准确性规则

- **禁止编造 API 名称、权限 scope、配置项**：涉及第三方平台（钉钉、飞书、GitHub 等）的 API 接口名、权限名、scope ID、参数名等，必须从官方文档或实际调用结果中获取，禁止凭印象或推测编写
- **查不到就明说**：如果无法通过搜索/抓取获得准确信息，直接告知用户"我无法确认，需要你从官方后台/文档中核实"，不要用看似合理的名称填充
- **引用来源**：写入配置文件的技术信息（API 地址、权限名、参数格式等），必须标注信息来源（官方文档 URL、用户提供、实际调用验证）
- **未验证信息标记**：如果信息尚未经过验证，必须用 `[待验证]` 标记，不得以确定语气写入

## 搜索策略规则

- **3 次失败即切换**：同一个搜索工具连续失败 3 次，必须立即切换到其他工具（Playwright 浏览器、不同搜索引擎、直接 WebFetch 目标网站），禁止无效重试
- **中文内容优先用百度**：WebSearch 对中文互联网覆盖差，搜索中文公司、中文新闻、中文行业信息时，优先用 Playwright 操作百度搜索，或用 SerpAPI 百度接口（如已配置）
- **并行搜索**：多个独立搜索必须并行发起，禁止串行等待
- **已有工具优先**：发起搜索前先检查环境中是否已有可用工具（如 Playwright MCP），不要忽略已配置的能力
- **付费 API 错误必须上报**：Brave Search、Tavily 等搜索 API 均为付费服务。调用返回 401/403/429 或余额不足相关错误时，必须立即明确告知用户（包含具体错误码和信息），不得静默忽略或自行跳过
- **付费 API 调用必须输出记录**：每次调用付费第三方 API 时，必须在对话中输出格式化记录：`[API调用] 工具名 | 查询: xxx | 状态: 200 OK | 结果: N 条`

### 搜索优先级

**关键词搜索**：

| 优先级 | 工具 | 场景 |
|--------|------|------|
| 1 | WebSearch | 通用搜索，首选 |
| 2 | SerpAPI | 中文搜索、site 限定（微信/小红书/知乎），必须直连不走代理 |
| 3 | Brave Search | 英文搜索效果好 |
| 4 | Tavily | WebSearch 不可用时的备选 |

**页面内容获取**：

先判断 URL 所属平台，再决定工具链路：

```
URL 属于已配置 API 的平台？（飞书 feishu.cn / 钉钉 dingtalk.com）
  ├─ 是 → 直接用平台 API（免费、稳定、结构化数据）
  └─ 否 → 通用抓取链路：
           ① WebFetch（普通页面）
           ② Jina Reader（WebFetch 拿到空壳/SPA，URL 前加 r.jina.ai/，免费）
           ③ Firecrawl（Jina Reader 失败，或需批量爬取多页面）
```

**已配置平台 API**：

| 平台 | URL 特征 | API |
|------|----------|-----|
| 飞书 | `*.feishu.cn` | 飞书开放平台（token 已配置） |
| 钉钉 | `*.dingtalk.com` | 钉钉开放平台（token 已配置，权限待开通） |
| GitHub | `github.com` | gh CLI |

**GitHub 操作**：优先使用 `gh` CLI（`gh search repos`、`gh repo view`、`gh issue list`、`gh pr list`）。报错 command not found → 提醒安装：`winget install GitHub.cli && gh auth login`

### 降级判定规则

**关键词搜索**：
- 返回 0 结果 → 计为失败，累计 3 次切换下一工具
- 搜索中文内容 → 跳过 WebSearch，直接用 SerpAPI
- API 报错（401/403/429）→ 立即切换，不等 3 次

**页面抓取**：
- WebFetch 返回空壳 HTML / 登录页 / 无实际内容 → 直接升级 Jina Reader
- 已知 SPA 域名（如 `open.dingtalk.com`）→ 跳过 WebFetch
- Jina Reader 也失败 → 升级 Firecrawl
- 需要登录且有平台 API → 跳过所有抓取工具，直接用 API
