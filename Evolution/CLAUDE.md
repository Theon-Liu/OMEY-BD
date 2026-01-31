---
project_name: "[项目名称]"
created: null
stage: "规划中"
tech_stack: []
---

# 项目上下文索引

本项目使用分层上下文管理。Claude Code 启动时自动读取此文件。

## 快速概览

- **项目名称**：[填写]
- **核心功能**：[一句话描述]
- **当前阶段**：[规划中/开发中/测试中/已上线]
- **技术栈**：[主要语言和框架]

## 上下文文件

| 文件 | 内容 | 条目数 |
|------|------|--------|
| [project.md](.context/project.md) | 项目背景、需求、目标 | - |
| [decisions.md](.context/decisions.md) | 技术决策记录 | - |
| [architecture.md](.context/architecture.md) | 系统架构设计 | - |
| [pitfalls.md](.context/pitfalls.md) | 踩坑记录、已知问题 | - |
| [progress.md](.context/progress.md) | 开发进度 | - |
| [domain.md](.context/domain.md) | 领域知识 | - |
| [references/](.context/references/) | 详细参考资料 | - |

---

## 使用说明

### 触发短语

| 说法 | 效果 |
|------|------|
| "更新上下文" / "记录这个" / "这是个坑" | 提取对话知识，写入对应文件 |
| "显示上下文" / "项目概览" | 展示上下文摘要 |
| "初始化上下文" | 创建上下文结构（新项目） |

### 渐进式加载

- **始终加载**：本文件（CLAUDE.md）
- **按需加载**：`.context/` 下的具体文件
- **深度内容**：`.context/references/` 下的详细资料

### 置信度过滤

只有置信度 ≥80% 的内容才会被记录，避免污染上下文。
