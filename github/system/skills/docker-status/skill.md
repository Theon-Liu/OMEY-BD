---
name: docker-status
description: 当用户说"/docker-status"时使用此技能
allowed-tools: Bash(docker ps:*)
disable-model-invocation: true
---

## 任务

显示所有 Docker 容器的状态信息。

## 执行步骤

### 1. 查看运行中的容器

```bash
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}\t{{.Image}}"
```

### 2. 查看所有容器（包括已停止）

```bash
docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}\t{{.Image}}"
```

### 3. 查看资源使用情况

```bash
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

## 输出格式

```
## Docker 容器状态

### 运行中
| 容器名 | 状态 | 端口 | 镜像 |
|--------|------|------|------|

### 已停止
| 容器名 | 状态 | 镜像 |
|--------|------|------|

### 资源使用
| 容器名 | CPU | 内存 |
|--------|-----|------|
```
