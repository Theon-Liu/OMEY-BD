---
name: github
description: 当用户说"/github"时使用此技能
allowed-tools: WebSearch, WebFetch(*), Bash(gh:*)
argument-hint: <keywords> [type]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

搜索 GitHub 仓库、Issues 或代码。

## 执行步骤

### 1. 解析参数

- 关键词: 搜索内容
- type (可选): `repo` / `issue` / `code`

### 2. 执行搜索

**搜索仓库:**
```bash
gh search repos "$ARGUMENTS" --limit 10
```

**搜索 Issues:**
```bash
gh search issues "$ARGUMENTS" --limit 10
```

**或使用 WebSearch:**
搜索 "site:github.com $ARGUMENTS"

### 3. 获取详情

对热门结果获取更多信息：
- Stars 数量
- 最后更新
- 描述
- 主要语言

## 输出格式

```
## GitHub 搜索: $ARGUMENTS

### 仓库
| 名称 | Stars | 描述 |
|------|-------|------|

### Issues (如有)
| 仓库 | 标题 | 状态 |
|------|------|------|

### 推荐
[最相关的结果说明]
```

## 示例

- `/github mcp servers` - 搜索 MCP 相关仓库
- `/github n8n custom node issue` - 搜索相关 Issues
