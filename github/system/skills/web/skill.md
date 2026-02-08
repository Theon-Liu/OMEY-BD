---
name: web
description: 当用户说"/web"时使用此技能
allowed-tools: WebSearch, WebFetch(*)
argument-hint: <keywords>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

搜索网页获取相关信息。

## 执行步骤

### 1. 执行搜索

使用 WebSearch 搜索 "$ARGUMENTS"。

### 2. 获取详情

对最相关的结果使用 WebFetch 获取详细内容。

### 3. 整理结果

提取关键信息，去除广告和无关内容。

## 输出格式

```
## 搜索结果: $ARGUMENTS

### 摘要
[简要回答用户问题]

### 详细信息
[整理后的关键内容]

### 来源
- [标题1](URL1)
- [标题2](URL2)
```

## 示例

- `/web n8n 最新版本` - 查询 n8n 最新版本
- `/web docker compose vs docker-compose` - 查询区别
