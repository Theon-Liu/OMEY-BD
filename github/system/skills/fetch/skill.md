---
name: fetch
description: 当用户说"/fetch"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, mcp__playwright__browser_close, Bash(curl:*)
argument-hint: <url> [method]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

获取网页内容，支持访问受限网站。

## 执行步骤

### 1. 解析参数

- URL: 要访问的网址
- method (可选): `browser` / `proxy` / `auto`（默认 auto）

### 2. 选择访问方式

**auto 模式（默认）:**
- 先尝试 Playwright 浏览器
- 失败则尝试代理 curl

**browser 模式:**
- 使用 Playwright MCP 打开浏览器访问

**proxy 模式:**
- 使用 curl + 代理访问

### 3. 浏览器方式

```
1. browser_navigate 打开 URL
2. browser_snapshot 获取页面内容
3. browser_close 关闭页面（可选）
```

### 4. 代理方式

```bash
curl -x http://127.0.0.1:10808 -s "$URL"
```

### 5. 提取内容

整理页面主要内容，去除导航、广告等。

## 输出格式

```
## 网页内容: $URL

### 访问方式
[browser / proxy]

### 页面标题
[标题]

### 主要内容
[整理后的内容]

### 链接
[页面中的重要链接]
```

## 示例

- `/fetch https://docs.n8n.io` - 自动选择方式
- `/fetch https://docs.n8n.io browser` - 强制浏览器
- `/fetch https://api.github.com proxy` - 强制代理
