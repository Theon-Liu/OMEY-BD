---
name: n8n-update
description: 当用户说"/n8n-update"时使用此技能
allowed-tools: Bash(docker pull:*), Bash(docker compose:*), Bash(docker ps:*)
argument-hint: [version]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

更新 n8n Docker 容器到最新版本或指定版本。

## 执行步骤

### 1. 检查当前版本

```bash
docker exec n8n n8n --version
```

### 2. 备份数据（重要）

提醒用户先执行 `/n8n-backup`。

### 3. 拉取新镜像

```bash
# 最新版本
docker pull n8nio/n8n:latest

# 指定版本
docker pull n8nio/n8n:$ARGUMENTS
```

### 4. 重启容器

```bash
docker compose down
docker compose up -d
```

### 5. 验证更新

```bash
docker exec n8n n8n --version
```

## 输出格式

```
## n8n 更新报告

### 版本信息
- 更新前: vX.X.X
- 更新后: vX.X.X

### 更新步骤
1. [x] 备份数据
2. [x] 拉取新镜像
3. [x] 重启容器
4. [x] 验证版本

### 状态
- 容器: 运行中
- 端口: 5678
```

## 注意

- 更新前务必备份数据
- 大版本更新可能有破坏性变更
- 建议先在测试环境验证
