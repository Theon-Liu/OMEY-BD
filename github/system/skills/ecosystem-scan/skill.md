---
name: ecosystem-scan
description: 当用户说"/ecosystem-scan"、"扫描生态"、"有什么新工具"、"升级建议"时使用此技能
allowed-tools: WebSearch, WebFetch(*), Bash(gh:*), Bash(*gh.exe*), Glob, Read
---

# AI 工具生态扫描

扫描 Claude Code 社区生态动态，与现有能力对比，给出升级建议。

## 执行步骤

### 步骤 1：盘点现有能力

读取以下目录，构建当前能力清单：

```
~/.claude/skills/     → 所有 skill 名称和描述
~/.claude/hooks/      → 所有 hook 脚本
~/.claude/rules/      → 所有规则文件
~/.claude/scripts/    → 所有工具脚本
```

用 Glob 扫描 `~/.claude/skills/*/skill.md`，Read 每个文件的 frontmatter 提取 name + description。
用 Glob 扫描 `~/.claude/hooks/*`、`~/.claude/rules/*`、`~/.claude/scripts/**/*`。

输出一份简洁的能力清单（名称 + 一句话描述），作为后续对比的基准。

### 步骤 2：并行搜索生态（4 组同时发起）

**必须并行执行以下 4 组搜索**，使用 4 个独立的工具调用：

**A 组 — GitHub 汇总仓库**：
```bash
gh search repos "awesome claude code" --sort stars --limit 5
gh search repos "claude code extensions" --sort stars --limit 5
```

**B 组 — 近期热门工具**：
```
WebSearch: "claude code MCP server new 2026"
WebSearch: "claude code hooks plugins 2026"
```

**C 组 — GitHub 新仓库**：
```bash
gh search repos "claude-code" --sort updated --limit 10
gh search repos "claude code skill" --sort updated --limit 5
```

**D 组 — npm 新包**：
```
WebSearch: "npm claude code MCP server 2026"
WebSearch: "npm @anthropic claude code tools"
```

### 步骤 3：获取详情

对搜索结果中 stars > 50 的仓库，用 `gh repo view <owner/repo>` 获取 README 摘要。
对搜索结果中的文章链接，用 WebFetch 获取关键内容。

**过滤规则**：
- 跳过明显无关的仓库（非工具类、非 Claude Code 相关）
- 跳过已归档（archived）的仓库
- 每组最多深入 3 个仓库，避免过度消耗

### 步骤 4：对比分析

将每个发现的工具/项目与步骤 1 的能力清单对比，标注关系：

| 标签 | 含义 | 处理 |
|------|------|------|
| **全新** | 现有能力完全没有覆盖的新方向 | 重点推荐 |
| **增强** | 可以增强现有某个能力 | 推荐评估 |
| **替代** | 功能与现有能力重叠但可能更好 | 列出对比 |
| **已覆盖** | 现有能力已完全覆盖 | 过滤掉，不出现在报告中 |

### 步骤 5：生成报告

按以下分类组织输出，每个条目包含名称、链接、一句话描述、与现有能力的关系。

## 输出格式

```markdown
# 生态扫描报告 [YYYY-MM-DD]

## 现有能力概览

- Skills: N 个 | Hooks: N 个 | Rules: N 个 | Scripts: N 个

## 发现

### MCP Server

| 项目 | Stars | 关系 | 说明 |
|------|-------|------|------|
| [名称](链接) | ⭐ N | 全新/增强 | 一句话描述 |

### Hooks & 插件

| 项目 | Stars | 关系 | 说明 |
|------|-------|------|------|
| [名称](链接) | ⭐ N | 全新/增强 | 一句话描述 |

### Skills & 模板

| 项目 | Stars | 关系 | 说明 |
|------|-------|------|------|
| [名称](链接) | ⭐ N | 全新/增强 | 一句话描述 |

### 工具 & 脚本

| 项目 | Stars | 关系 | 说明 |
|------|-------|------|------|
| [名称](链接) | ⭐ N | 全新/增强 | 一句话描述 |

## 优先行动建议

1. **[高优先级]** [具体建议 + 原因]
2. **[中优先级]** [具体建议 + 原因]
3. **[低优先级]** [具体建议 + 原因]

## 搜索覆盖

- GitHub 仓库搜索: N 个结果
- Web 搜索: N 篇文章
- 过滤掉"已覆盖": N 个
```

## 注意事项

- 搜索遵循 `rules/flow-control.md` 中的并行搜索和降级规则
- 付费 API 调用需输出记录
- 如果 `gh` 命令不可用，跳过 GitHub 搜索组，用 WebSearch 替代
- 报告中不包含"已覆盖"的工具，只展示有价值的新发现

## 示例

- `/ecosystem-scan` — 全面扫描生态动态
- `有什么新工具` — 快速查看近期新工具
- `升级建议` — 聚焦可升级的现有能力
