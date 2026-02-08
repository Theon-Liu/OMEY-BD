---
name: links
description: 当用户说"/links"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot
argument-hint: <url> [filter]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

提取网页中的所有链接。

## 执行步骤

### 1. 访问页面

使用 Playwright 打开目标页面。

### 2. 提取链接

获取所有 a 标签的 href 属性。

### 3. 分类整理

按类型分类：
- 内部链接（同域名）
- 外部链接（其他域名）
- 资源链接（文件下载）
- 锚点链接（#xxx）

### 4. 过滤（可选）

根据 filter 参数筛选：
- `internal` - 只显示内部链接
- `external` - 只显示外部链接
- `keyword` - 包含关键词的链接

## 输出格式

```
## 链接提取: $URL

### 统计
- 总链接数: X
- 内部链接: X
- 外部链接: X

### 内部链接
| 文字 | URL |
|------|-----|

### 外部链接
| 文字 | URL | 域名 |
|------|-----|------|
```

## 示例

- `/links https://xxx` - 提取所有链接
- `/links https://xxx internal` - 只提取内部链接
- `/links https://xxx docs` - 包含 docs 的链接
