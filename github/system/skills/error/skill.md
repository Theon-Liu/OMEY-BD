---
name: error
description: 当用户说"/error"时使用此技能
allowed-tools: WebSearch, WebFetch(*)
argument-hint: <error-message>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

搜索错误信息的解决方案。

## 执行步骤

### 1. 清理错误信息

去除路径、时间戳等无关信息，提取核心错误。

### 2. 多源搜索

搜索以下来源：
- Stack Overflow
- GitHub Issues
- 官方文档
- 技术博客

搜索: "$ARGUMENTS solution" 或 "$ARGUMENTS fix"

### 3. 整理解决方案

按可行性排序，提供具体步骤。

## 输出格式

```
## 错误分析: $ARGUMENTS

### 错误类型
[错误分类和简要说明]

### 常见原因
1. [原因1]
2. [原因2]
3. [原因3]

### 解决方案

#### 方案 1（推荐）
[具体步骤]

#### 方案 2
[具体步骤]

### 预防措施
[如何避免此错误]

### 参考链接
- [来源1](URL)
- [来源2](URL)
```

## 示例

- `/error ECONNREFUSED` - 连接被拒绝
- `/error Cannot find module` - 模块找不到
- `/error docker: permission denied` - Docker 权限问题
