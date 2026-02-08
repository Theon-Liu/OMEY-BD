---
name: restart
description: 当用户说"/restart"时使用此技能
allowed-tools: Bash(docker restart:*), Bash(docker ps:*)
argument-hint: <container-name>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

重启指定的 Docker 容器。

## 执行步骤

### 1. 确认容器存在

```bash
docker ps -a --format "{{.Names}}" | grep -w "$ARGUMENTS"
```

### 2. 重启容器

```bash
docker restart $ARGUMENTS
```

### 3. 确认状态

```bash
docker ps --filter "name=$ARGUMENTS" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

## 输出格式

```
## 容器重启: $ARGUMENTS

### 操作结果
- 状态: 成功/失败
- 当前状态: [容器状态]
- 端口: [端口映射]
```

## 示例

- `/restart n8n` - 重启 n8n 容器
