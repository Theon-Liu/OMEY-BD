---
name: n8n-backup
description: 当用户说"/n8n-backup"时使用此技能
allowed-tools: Bash(docker exec:*), Bash(tar:*), Bash(cp:*), Bash(mkdir:*)
argument-hint: [path]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

备份 n8n 的数据、工作流和凭证。

## 执行步骤

### 1. 确定备份路径

默认: `./n8n-backup-{timestamp}`
自定义: $ARGUMENTS

### 2. 导出工作流

```bash
docker exec n8n n8n export:workflow --all --output=/tmp/workflows.json
docker cp n8n:/tmp/workflows.json ./backup/
```

### 3. 导出凭证

```bash
docker exec n8n n8n export:credentials --all --output=/tmp/credentials.json
docker cp n8n:/tmp/credentials.json ./backup/
```

### 4. 备份数据目录

备份 `.n8n` 目录（包含数据库）。

### 5. 打包备份

```bash
tar -czvf n8n-backup-{timestamp}.tar.gz backup/
```

## 输出格式

```
## n8n 备份报告

### 备份内容
- 工作流: X 个
- 凭证: X 个
- 数据库: ✓

### 备份文件
- 路径: [备份路径]
- 大小: X MB
- 时间: [时间戳]

### 恢复命令
[恢复步骤说明]
```
