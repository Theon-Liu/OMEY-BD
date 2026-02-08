# AIParadigm API - AI 能力扩展平台

为 Claude Code 等 AI 工具提供统一的 API 代理网关和用量审计服务，扩展 AI 的网络搜索、文档处理等多种能力。

## 功能特性

- **API 代理网关**：基于 [New API](https://github.com/Calcium-Ion/new-api) 的统一 API 管理
- **多密钥管理**：支持多组 API 密钥配置和一键切换
- **用量审计**：记录所有 API 请求的 Token 用量、延迟、状态等指标
- **自动清理**：审计日志 30 天自动过期
- **容器化部署**：Docker Compose 一键启动全部服务

## 快速开始

### 前置要求

- Docker Desktop
- Python 3.x（用于配置切换工具）

### 启动服务

```bash
cd api
docker-compose up -d
```

启动后可访问：
- New API 管理面板：`http://localhost:3000`
- 审计服务（待实现）：`http://localhost:8080`

### 切换 API 配置

```bash
# 方式一：命令行
python switch_api.py

# 方式二：Windows 双击
.\切换API.bat
```

工具会列出所有可用配置，选择后自动更新所有子项目的 Claude Code 设置。

## 架构说明

```
客户端 ──▶ New API (3000) ──▶ 上游 AI API
               │
          Audit Service (8080)
               │
         ┌─────┴─────┐
     PostgreSQL    Redis
```

| 组件 | 说明 |
|------|------|
| **New API** | API 网关，负责请求路由、密钥管理、负载均衡 |
| **PostgreSQL** | 存储用户数据、API 配置和审计日志 |
| **Redis** | 会话缓存和请求限流 |
| **Audit Service** | 请求审计和用量统计（开发中） |

## 已集成的 API 服务

| 服务 | 状态 | 用途 |
|------|------|------|
| New API 代理 (api.lvis.lol) | 已配置 | AI 模型 API 代理网关 |
| 备选代理 (fucheers.top) | 已配置 | 备用 API 代理 |
| 飞书开放平台 | 已配置 | 文档读取、妙记转录 |
| Tavily Search | 已配置 | 网页搜索（WebSearch 备选） |
| Brave Search | 已配置 | 网页搜索（英文效果好） |
| 钉钉开放平台 | 待配置 | 待接入 |

## 项目结构

```
api/
├── docker-compose.yml      # Docker 编排配置
├── init-audit.sql          # 审计日志表 DDL
├── api_configs.json        # API 密钥配置（不提交 Git）
├── switch_api.py           # API 配置切换工具
├── 切换API.bat             # Windows 快捷入口
├── audit/                  # 审计服务源码（待开发）
├── data/                   # Docker 持久化数据卷
│   ├── new-api/
│   ├── postgres/
│   └── redis/
└── .claude/
    ├── settings.local.json # Claude Code 项目配置
    └── export-sessions.ps1 # 会话导出工具
```

## 审计日志

审计表 `audit_logs` 记录以下信息：

| 字段 | 说明 |
|------|------|
| request_id | 请求唯一标识 |
| user_id / api_key | 调用者身份 |
| model / endpoint | 调用的模型和接口 |
| input_tokens / output_tokens | Token 用量 |
| latency_ms | 请求延迟 |
| status_code / error_message | 响应状态 |

数据保留 30 天，需配合 cron 或应用层定时清理。

## 开发计划

- [ ] 实现 audit-service 审计服务
- [ ] 接入钉钉开放平台 API
- [ ] 添加 Grafana 监控面板
- [ ] 完善 .gitignore
