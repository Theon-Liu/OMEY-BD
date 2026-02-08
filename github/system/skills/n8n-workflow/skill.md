---
name: n8n-workflow
description: 当用户说"/n8n-workflow"时使用此技能
allowed-tools: Bash(docker exec:*), Bash(docker cp:*), Read, Write
argument-hint: <export|import> [file]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

导出或导入 n8n 工作流。

## 执行步骤

### 导出 (export)

```bash
# 导出所有工作流
docker exec n8n n8n export:workflow --all --output=/tmp/workflows.json
docker cp n8n:/tmp/workflows.json ./workflows.json

# 导出单个工作流
docker exec n8n n8n export:workflow --id=<workflow-id> --output=/tmp/workflow.json
```

### 导入 (import)

```bash
# 导入工作流
docker cp ./workflows.json n8n:/tmp/workflows.json
docker exec n8n n8n import:workflow --input=/tmp/workflows.json
```

## 输出格式

### 导出

```
## 工作流导出

### 导出的工作流
| ID | 名称 | 节点数 |
|----|------|--------|

### 文件
- 路径: ./workflows.json
- 大小: X KB
```

### 导入

```
## 工作流导入

### 导入结果
- 成功: X 个
- 失败: X 个

### 详情
| 名称 | 状态 |
|------|------|
```
