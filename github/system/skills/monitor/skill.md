---
name: monitor
description: 当用户说"/monitor"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, Bash(curl:*)
argument-hint: <url> [interval]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

监控网页内容变化。

## 执行步骤

### 1. 解析参数

- URL: 要监控的网址
- interval (可选): 检查间隔（秒），默认 60

### 2. 获取当前内容

访问页面，记录当前内容快照。

### 3. 对比变化

与上次快照对比，识别变化部分：
- 新增内容
- 删除内容
- 修改内容

### 4. 报告变化

高亮显示变化的部分。

## 输出格式

```
## 页面监控: $URL

### 当前状态
- 检查时间: [时间]
- 页面标题: [标题]

### 变化检测
- 状态: 有变化 / 无变化

### 变化详情（如有）
#### 新增
[新增内容]

#### 删除
[删除内容]

#### 修改
[修改内容]
```

## 示例

- `/monitor https://example.com` - 检查页面变化
