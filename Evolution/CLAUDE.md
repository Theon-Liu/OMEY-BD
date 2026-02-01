---
project_name: "Evolution"
created: 2026-01-31
stage: "开发中"
tech_stack: [Claude Code, Markdown, YAML]
---

# Evolution - Claude Code 个人进化系统

让 AI 成为**懂你的助手**、**帮你成长的教练**和**你的知识延伸**。

## 快速概览

- **项目名称**：Evolution
- **核心功能**：构建持久化用户画像，让 AI 成为自我认知的镜子
- **当前阶段**：开发中
- **技术栈**：Claude Code Skills、Markdown、YAML

## 三个核心诉求

1. **构建持久化的"我和我的世界"**：让新会话继承对用户的理解（身份、偏好、目标、关系网络）
2. **AI 作为成长教练**：发现盲点、记录模式、追踪进步、主动反馈
3. **构建个人知识库**：存储 AI 不知道的行业 know-how、专业经验、领域洞察（自己的和他人的）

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
