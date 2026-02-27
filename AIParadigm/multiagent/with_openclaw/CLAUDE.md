# with_openclaw

## 项目简介

OpenClaw + Claude Code 多 Agent 协作系统。记录 OpenClaw 平台的完整生态架构、与 Claude Code 的双向协作模式，以及基于此的多 Agent 实践经验。

## 项目技术栈

- OpenClaw（AI Agent 平台，Mac Mini 24/7 运行）
- Claude Code（本地开发 CLI）
- 飞书（IM 集成，WebSocket 长连接）
- V2RayXS（代理网络）
- 阿里云 ECS（云端 Agent 部署）

## 目录结构

```
with_openclaw/
├── CLAUDE.md              # 项目说明
├── TECHNICAL.md           # 技术文档（架构、设计、运维）
├── FEISHU_APPROVAL_PITFALLS.md  # 飞书远程审批踩坑记录
├── approval_server.py     # ECS 审批服务端（部署到 106.14.38.162）
├── api_switch/            # API 切换工具
└── .claude/               # Claude Code 配置
```

## 开发规范

- 遵循项目现有的代码风格和架构模式
- 添加新功能前先了解现有实现
- 重要变更前与用户确认方案
