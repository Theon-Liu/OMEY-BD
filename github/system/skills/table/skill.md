---
name: table
description: 当用户说"/table"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, mcp__playwright__browser_evaluate
argument-hint: <url> [table-index]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

提取网页中的表格数据。

## 执行步骤

### 1. 访问页面

使用 Playwright 打开目标页面。

### 2. 识别表格

查找页面中的所有 table 元素。

### 3. 提取数据

解析表格结构：
- 表头 (thead/th)
- 数据行 (tbody/tr/td)

### 4. 格式化输出

转换为 Markdown 表格或 JSON 格式。

## 输出格式

```
## 表格提取: $URL

### 发现的表格
共 X 个表格

### 表格 1
| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 数据 | 数据 | 数据 |

### 表格 2
...

### 导出格式
- Markdown: ✓
- JSON: [可选导出]
- CSV: [可选导出]
```

## 示例

- `/table https://xxx` - 提取所有表格
- `/table https://xxx 0` - 只提取第一个表格
