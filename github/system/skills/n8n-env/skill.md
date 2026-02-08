---
name: n8n-env
description: 当用户说"/n8n-env"时使用此技能
allowed-tools: Read, Bash(docker inspect:*)
disable-model-invocation: true
---

## 任务

查看当前 n8n 容器的环境变量配置。

## 执行步骤

### 1. 获取容器环境变量

```bash
docker inspect n8n --format '{{range .Config.Env}}{{println .}}{{end}}'
```

### 2. 读取 docker-compose.yml

查找 n8n 相关的 docker-compose 配置文件。

### 3. 读取 .env 文件

查找项目中的 .env 文件。

### 4. 分类显示

将环境变量按类别分组：
- 基础配置 (N8N_HOST, N8N_PORT)
- 认证配置 (N8N_BASIC_AUTH_*)
- Webhook 配置 (WEBHOOK_URL)
- 数据库配置 (DB_*)
- 其他配置

## 输出格式

```
## n8n 环境变量配置

### 基础配置
| 变量 | 值 | 说明 |
|------|-----|------|
| N8N_HOST | xxx | 主机地址 |
| N8N_PORT | 5678 | 端口 |

### 认证配置
| 变量 | 值 | 说明 |
|------|-----|------|
| N8N_BASIC_AUTH_ACTIVE | true | 启用认证 |

### Webhook 配置
| 变量 | 值 | 说明 |
|------|-----|------|
| WEBHOOK_URL | https://... | Webhook 地址 |

### 配置文件位置
- docker-compose.yml: [路径]
- .env: [路径]
```

## 常用环境变量说明

| 变量 | 说明 |
|------|------|
| N8N_HOST | n8n 访问域名 |
| N8N_PROTOCOL | http 或 https |
| WEBHOOK_URL | Webhook 回调地址 |
| N8N_BASIC_AUTH_ACTIVE | 是否启用基本认证 |
| GENERIC_TIMEZONE | 时区设置 |
