---
name: context-init
description: 当用户说"初始化上下文"、"创建上下文结构"、"新项目上下文"、"/context-init"时使用此技能
---

# 初始化项目上下文

创建标准化的项目上下文管理结构。

## 执行步骤

### 1. 检查现有结构

检查当前目录是否已有 `.context/` 目录：
- 如果存在，询问用户是否要重置
- 如果不存在，继续创建

### 2. 创建目录结构

```
.context/
├── project.md      # 项目背景、需求、目标
├── decisions.md    # 技术决策记录(ADR)
├── architecture.md # 系统架构
├── pitfalls.md     # 踩坑记录
├── progress.md     # 开发进度
├── domain.md       # 领域知识
└── references/     # 详细参考资料（按需加载）
```

### 3. 创建带元数据的模板文件

每个文件使用 YAML frontmatter：

```yaml
---
last_updated: 2026-01-30
entry_count: 0
tags: []
---
```

### 4. 创建 CLAUDE.md 索引

包含项目概览和上下文文件链接。

### 5. 引导用户填写

询问并填写：
- 项目名称
- 核心功能（一句话）
- 当前阶段
- 主要技术栈

## 模板内容

### CLAUDE.md

```markdown
---
project_name: "[项目名称]"
created: "2026-01-30"
stage: "开发中"
---

# 项目上下文索引

## 快速概览

- **项目**：[项目名称]
- **核心功能**：[一句话描述]
- **当前阶段**：[规划中/开发中/测试中/已上线]
- **技术栈**：[主要语言和框架]

## 上下文文件

| 文件 | 内容 | 条目数 |
|------|------|--------|
| [project.md](.context/project.md) | 项目背景、需求 | - |
| [decisions.md](.context/decisions.md) | 技术决策 | - |
| [architecture.md](.context/architecture.md) | 系统架构 | - |
| [pitfalls.md](.context/pitfalls.md) | 踩坑记录 | - |
| [progress.md](.context/progress.md) | 开发进度 | - |
| [domain.md](.context/domain.md) | 领域知识 | - |

## 使用说明

- 说"更新上下文"自动提取对话知识
- 说"显示上下文"查看项目概览
- 详细内容存放在 `.context/references/`
```

## 完成后输出

```
✓ 上下文结构已创建

已创建文件：
- CLAUDE.md（项目索引）
- .context/project.md
- .context/decisions.md
- .context/architecture.md
- .context/pitfalls.md
- .context/progress.md
- .context/domain.md
- .context/references/（详细内容目录）

下一步：
1. 填写 .context/project.md 中的项目背景
2. 对话中产生重要信息时，说"更新上下文"
```
