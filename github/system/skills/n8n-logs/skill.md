---
name: n8n-logs
description: 当用户说"/n8n-logs"时使用此技能
allowed-tools: Bash(docker logs:*)
argument-hint: [error|warn|all]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

查看 n8n 容器日志，支持按级别过滤。

## 执行步骤

### 1. 解析参数

- `error` - 只显示错误
- `warn` - 显示警告和错误
- `all` 或空 - 显示所有日志

### 2. 获取日志

```bash
docker logs --tail 200 n8n 2>&1
```

### 3. 过滤日志

根据参数过滤：
- error: 搜索 `error`, `Error`, `ERROR`, `failed`, `Failed`
- warn: 搜索 `warn`, `Warning`, `WARNING`

### 4. 分析常见问题

识别常见 n8n 错误：
- 节点执行失败
- 凭证错误
- Webhook 问题
- 内存不足

## 输出格式

```
## n8n 日志分析

### 过滤级别
[error/warn/all]

### 错误统计
- 错误数: X
- 警告数: X

### 错误详情
| 时间 | 级别 | 消息 |
|------|------|------|

### 可能的原因和建议
[分析和建议]
```
