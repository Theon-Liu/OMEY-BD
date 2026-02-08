---
name: crawl
description: 当用户说"/crawl"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, mcp__playwright__browser_click
argument-hint: <url> [depth]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

从指定 URL 开始，爬取网站的多个页面内容。

## 执行步骤

### 1. 解析参数

- URL: 起始网址
- depth: 爬取深度（默认 2，最大 5）

### 2. 爬取流程

```
1. 访问起始页面
2. 提取页面内容和链接
3. 过滤同域名链接
4. 递归访问子页面（按深度）
5. 汇总所有内容
```

### 3. 链接过滤

- 只爬取同域名页面
- 排除静态资源（.css, .js, .png 等）
- 排除锚点链接（#xxx）
- 去重

## 输出格式

```
## 爬取报告: $URL

### 统计
- 爬取深度: X
- 页面数量: X
- 总耗时: Xs

### 页面列表
| URL | 标题 | 状态 |
|-----|------|------|

### 内容摘要
[各页面主要内容摘要]

### 站点结构
[页面层级关系]
```

## 示例

- `/crawl https://docs.n8n.io 2` - 爬取 2 层深度
