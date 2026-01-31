# 项目上下文索引

本项目使用分层上下文管理，相关知识按类别存储在 `.context/` 目录。

## 上下文文件

| 文件 | 内容 | 更新频率 |
|------|------|----------|
| [project.md](.context/project.md) | 项目背景、用户需求、目标 | 项目初期 |
| [decisions.md](.context/decisions.md) | 技术决策记录(ADR) | 有重要决策时 |
| [architecture.md](.context/architecture.md) | 系统架构、模块设计 | 架构变更时 |
| [pitfalls.md](.context/pitfalls.md) | 踩坑记录、已知难点 | 发现问题时 |
| [progress.md](.context/progress.md) | 开发进度、TODO | 持续更新 |
| [domain.md](.context/domain.md) | 领域知识（ASR、直播等） | 学习新知识时 |

## 使用说明

Claude Code 启动时会读取此文件，并根据需要加载具体上下文文件。

---

## 快速概览

- **项目**：直播AI问答助手
- **平台**：微信视频号
- **核心功能**：语音识别 → 问题检测 → AI回答 → 提词器展示
- **当前阶段**：MVP完成，待测试
