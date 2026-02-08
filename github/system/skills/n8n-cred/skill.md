---
name: n8n-cred
description: 当用户说"/n8n-cred"时使用此技能
allowed-tools: Bash(docker exec:*), Read
argument-hint: <list|export> [name]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

管理 n8n 的凭证配置。

## 执行步骤

### list - 列出所有凭证

```bash
docker exec n8n n8n export:credentials --all --output=/tmp/creds.json
docker cp n8n:/tmp/creds.json /tmp/
```

解析并显示凭证列表（隐藏敏感值）。

### export - 导出凭证

```bash
docker exec n8n n8n export:credentials --all --output=/tmp/credentials.json
docker cp n8n:/tmp/credentials.json ./credentials-backup.json
```

## 输出格式

### list

```
## n8n 凭证列表

| 名称 | 类型 | 创建时间 |
|------|------|----------|

总计: X 个凭证
```

### export

```
## 凭证导出

- 文件: ./credentials-backup.json
- 数量: X 个
- 大小: X KB

⚠️ 注意: 凭证文件包含敏感信息，请妥善保管
```

## 安全提示

- 导出的凭证包含加密的敏感数据
- 不要将凭证文件提交到版本控制
- 建议加密存储备份文件
