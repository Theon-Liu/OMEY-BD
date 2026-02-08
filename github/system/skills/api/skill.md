---
name: api
description: 当用户说"/api"时使用此技能
allowed-tools: WebSearch, WebFetch(*)
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

根据用户输入的 API 名称和端点，查找相关文档并提供详细信息。

## 执行步骤

1. 解析 $ARGUMENTS，识别 API 名称和具体端点/关键词
2. 使用 WebSearch 搜索 "$ARGUMENTS API documentation official"
3. 使用 WebFetch 获取最相关的文档页面
4. 整理并返回结构化的 API 信息

## 输出格式

```
## [API名称] - [端点名称]

### 接口信息
- 方法: GET/POST/PUT/DELETE
- URL: https://api.example.com/endpoint

### 请求参数
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|

### 响应示例
{
  "data": ...
}

### 代码示例
curl / Python / JavaScript 示例
```

## 常用 API 文档

- n8n: https://docs.n8n.io/api/
- GitHub: https://docs.github.com/en/rest
- OpenAI: https://platform.openai.com/docs/api-reference
