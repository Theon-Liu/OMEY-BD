---
name: research
description: 当用户说"/research"、"调研一下"、"帮我调研"、"研究一下"时使用此技能
allowed-tools: WebSearch, WebFetch(*), Bash(python:*), Bash(curl:*), Bash(ssh:*)
argument-hint: <调研主题>
---

## 参数

用户输入: $ARGUMENTS

## 核心原则

**禁止跳过调研直接回答。** 即使你认为答案显而易见，也必须先执行搜索验证后再给出结论。
这是一个深度调研技能，不是简单问答。必须动用全部搜索能力矩阵。

## 任务

对 "$ARGUMENTS" 进行全方位深度调研，综合多个搜索引擎和信息源的结果给出可靠结论。

## 搜索能力矩阵

按以下优先级和场景调用，**至少使用 3 个独立信息源**，独立搜索必须**并行发起**：

### 关键词搜索引擎

| 优先级 | 工具 | 场景 | 调用方式 |
|--------|------|------|----------|
| 1 | WebSearch | 通用搜索，首选 | 直接调用 |
| 2 | SerpAPI | 中文搜索、site 限定（微信/小红书/知乎） | `python` 脚本，必须直连不走代理 |
| 3 | Brave Search | 英文搜索效果好 | `python` 脚本，走代理 |
| 4 | Tavily | WebSearch 不可用时的备选 | `python` 脚本，走代理 |

### 页面内容获取

| 优先级 | 工具 | 场景 |
|--------|------|------|
| 1 | 平台 API | URL 属于已配置平台（飞书/钉钉/GitHub） |
| 2 | WebFetch | 普通页面 |
| 3 | Jina Reader | WebFetch 返回空壳/SPA（URL 前加 `r.jina.ai/`） |
| 4 | Firecrawl | Jina 也失败，或需批量爬取 |

### API 凭证（按需读取 `~/.claude/rules/api-search.md`）

- **SerpAPI**: key=`43aff26e155bc2b89cbeb115b393f2a46fbae5baacb4f05d016f9648290c746b`，直连不走代理
- **Brave**: key=`BSAbtxwZcJiexM-iOYmZ7eMLI4ykF7P`，走代理
- **Tavily**: key=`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`，走代理
- **Firecrawl**: key=`fc-18fcc80c61d649e7b9b5bd0bc8f78c9b`，走代理

## 执行步骤

### 1. 判断语言和领域

- 中文主题（中文公司、中文新闻、国内行业）→ 优先 SerpAPI 百度/Google 中文
- 英文主题 → 优先 WebSearch + Brave Search
- 技术主题 → 加上 GitHub（`gh search repos` / `gh search issues`）
- 产品/工具主题 → 加上官网 WebFetch

### 2. 并行发起多源搜索（至少 3 个源）

同时发起多个搜索请求，不要串行等待。示例组合：

**中文调研**：WebSearch + SerpAPI(google/zh-cn) + SerpAPI(baidu) 并行
**英文调研**：WebSearch + Brave Search + GitHub 并行
**产品调研**：WebSearch + Brave Search + 官网 WebFetch 并行

每个搜索调用后记录：`[API调用] 工具名 | 查询: xxx | 状态: 200 OK | 结果: N 条`

### 3. 降级处理

- WebSearch 返回 0 结果 → 计为失败，累计 3 次切换
- API 报错（401/403/429）→ 立即切换，不等 3 次，并告知用户
- 搜索中文内容 WebSearch 无结果 → 跳过，直接用 SerpAPI

### 4. 深入获取关键页面

对最相关的 3-5 个结果，用 WebFetch 获取详细内容。
WebFetch 返回空壳 → Jina Reader（`r.jina.ai/URL`）→ Firecrawl

### 5. 交叉验证与综合

- 对比多个信息源，标注一致和矛盾的信息
- 区分事实和观点
- 标注信息时效性（发布日期）

## 输出格式

```
## 调研报告: $ARGUMENTS

### 结论
[一段话总结核心发现]

### 详细发现

#### [发现1标题]
[内容，标注来源]

#### [发现2标题]
[内容，标注来源]

### 信息源对比
| 信息源 | 关键观点 | 时效性 |
|--------|----------|--------|
| [来源1] | [观点] | [日期] |
| [来源2] | [观点] | [日期] |

### 不确定/待验证
[多源矛盾或无法确认的信息]

### 来源
- [标题1](URL1)
- [标题2](URL2)
```

## 示例

- `/research openclaw 最新版本和更新日志` - 调研 openclaw 产品信息
- `/research V2RayXS TUN mode macOS 问题` - 调研技术问题
- `/research LangGraph vs CrewAI 2026` - 调研技术选型
- `/research 小红书 AI 博主变现方式` - 调研行业信息
