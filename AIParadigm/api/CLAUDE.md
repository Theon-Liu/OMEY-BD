# API 管理平台

## 项目简介

New API 网关 + 审计服务，为 Claude Code 等 AI 工具提供统一的 API 代理和用量审计。

## 技术架构

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│ Claude Code  │────▶│  New API      │────▶│  上游 AI API  │
│ / 其他客户端 │     │  (Port 3000)  │     │  (OpenAI等)   │
└─────────────┘     └──────┬───────┘     └──────────────┘
                           │
                    ┌──────▼───────┐
                    │ Audit Service │
                    │  (Port 8080)  │
                    └──────┬───────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──┐  ┌──────▼──┐  ┌─────▼───┐
       │PostgreSQL│  │  Redis   │  │ 审计日志 │
       └─────────┘  └─────────┘  └─────────┘
```

## 服务组成

| 服务 | 端口 | 镜像 | 说明 |
|------|------|------|------|
| new-api | 3000 | calciumion/new-api:latest | API 网关主服务 |
| postgres | 5432 | postgres:15-alpine | 数据持久化 |
| redis | 6379 | redis:7-alpine | 缓存和会话管理 |
| audit-service | 8080 | 自建 (./audit) | 请求审计（待实现） |

## API Key 配置

项目通过 `api_configs.json` 管理多组 API 密钥，使用 `switch_api.py` 一键切换。

**当前可用配置**（6 组）：
- 5 组指向 `https://api.lvis.lol`（主代理）
- 1 组指向 `https://www.fucheers.top`（备选代理）

**切换方式**：
```bash
python switch_api.py        # 命令行
.\切换API.bat               # 双击运行
```

切换工具会自动更新所有子项目的 `.claude/settings.local.json`。

## 关键文件

```
api/
├── docker-compose.yml      # Docker 编排配置
├── init-audit.sql          # 审计日志表初始化 SQL
├── api_configs.json        # API 密钥配置（敏感，勿提交）
├── switch_api.py           # API 配置切换工具
├── 切换API.bat             # Windows 快捷启动
├── audit/                  # 审计服务代码（待实现）
├── data/                   # Docker 数据卷（自动生成）
└── .claude/
    ├── settings.local.json # Claude Code 本地配置
    └── export-sessions.ps1 # 会话导出脚本
```

## 开发规范

- 修改 `docker-compose.yml` 前先确认当前容器状态
- `api_configs.json` 包含敏感密钥，禁止提交到 Git
- 审计服务开发在 `audit/` 目录下进行
- 数据库变更需同步更新 `init-audit.sql`

## 常用命令

```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f new-api

# 重建并启动
docker-compose up -d --build

# 停止所有服务
docker-compose down
```

## 待办事项

- [ ] 实现 audit-service 审计服务
- [ ] 配置钉钉开放平台 API
- [ ] 添加 .gitignore 排除敏感文件和数据卷
