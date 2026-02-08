---
name: extract
description: 当用户说"/extract"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, mcp__playwright__browser_evaluate
argument-hint: <url> <selector>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

从网页中提取特定元素的内容。

## 执行步骤

### 1. 解析参数

- URL: 目标网址
- selector: 元素选择器或类型
  - `table` - 表格
  - `list` - 列表
  - `heading` - 标题
  - `link` - 链接
  - CSS 选择器（如 `.class`, `#id`）

### 2. 访问页面

使用 Playwright 打开页面。

### 3. 提取元素

根据选择器提取匹配的元素内容。

### 4. 格式化输出

将提取的内容整理为结构化格式。

## 输出格式

```
## 元素提取: $URL

### 选择器
$selector

### 匹配数量
X 个元素

### 提取内容
[结构化的元素内容]
```

## 示例

- `/extract https://xxx table` - 提取所有表格
- `/extract https://xxx .article` - 提取 class=article 的元素
- `/extract https://xxx h1,h2,h3` - 提取所有标题
