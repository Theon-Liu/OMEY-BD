---
name: logs
description: 当用户说"/logs"时使用此技能
allowed-tools: Bash(docker logs:*)
argument-hint: <container-name> [lines]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

查看指定 Docker 容器的日志。

## 执行步骤

### 1. 解析参数

- 第一个参数：容器名称
- 第二个参数（可选）：显示行数，默认 100

### 2. 查看日志

```bash
docker logs --tail 100 <container-name> 2>&1
```

### 3. 如果有错误，高亮显示

搜索日志中的 error、Error、ERROR、failed、Failed 等关键词。

## 输出格式

```
## 容器日志: <container-name>

### 最近日志
[日志内容]

### 发现的错误
[错误信息汇总]
```

## 示例

- `/logs n8n` - 查看 n8n 容器最近 100 行日志
- `/logs n8n 500` - 查看最近 500 行
