---
name: me-init
description: 当用户说"初始化个人档案"、"创建个人上下文"、"/me-init"时使用此技能
---

# 初始化个人上下文系统

在 `~/.claude/evolution/` 创建个人上下文结构。

## 执行步骤

### 1. 检查现有结构

检查 `~/.claude/evolution/` 是否存在：
- 如果存在，询问用户是否要重置
- 如果不存在，继续创建

### 2. 创建目录结构

```bash
mkdir -p ~/.claude/evolution/me/journal ~/.claude/evolution/me/references ~/.claude/evolution/people
```

### 3. 创建文件

创建以下文件：

- `me/PROFILE.md` - 个人画像
- `me/patterns.md` - 行为模式观察
- `me/growth.md` - 成长档案
- `me/observations.md` - 观察缓冲区
- `relationships.md` - 关系网络
- `people/` - 其他人的画像目录

### 4. 引导用户填写

询问并填写 PROFILE.md 中的关键信息：

1. **职业/角色**：你是做什么的？
2. **技能专长**：你擅长什么？正在学什么？
3. **沟通偏好**：喜欢怎样的沟通风格？
4. **当前目标**：短期和长期目标是什么？

### 5. 完成输出

```
✓ 个人上下文系统已初始化

已创建：
- ~/.claude/evolution/me/PROFILE.md（个人画像）
- ~/.claude/evolution/me/patterns.md（模式观察）
- ~/.claude/evolution/me/growth.md（成长档案）
- ~/.claude/evolution/me/observations.md（观察缓冲区）
- ~/.claude/evolution/me/journal/（定期总结目录）
- ~/.claude/evolution/relationships.md（关系网络）
- ~/.claude/evolution/people/（其他人画像目录）

下一步：
1. 我会在对话中逐步了解你
2. 观察到模式时会主动告诉你
3. 每周可以说"周总结"回顾
```

## 文件模板

### PROFILE.md

```yaml
---
last_updated: [当前日期]
version: 1
---

# 个人画像

## 基本身份
- **职业**：[用户回答]
- **背景**：[用户回答]
- **当前角色**：[用户回答]

## 技能与专长
- **擅长**：[用户回答]
- **正在学习**：[用户回答]
- **想要发展**：[用户回答]

## 工作偏好
- **沟通风格**：[用户回答]
- **决策方式**：[用户回答]
- **工作节奏**：[用户回答]

## 当前目标

### 短期（本月）
- [用户回答]

### 中期（本季度）
- [用户回答]

### 长期（今年/人生）
- [用户回答]

## 关键上下文
- [用户补充的重要背景]
```

### patterns.md

```yaml
---
last_updated: null
observation_count: 0
---

# 行为与思维模式

## 思维模式

## 沟通模式

## 工作模式

## 模式更新日志

| 日期 | 模式 | 变化 |
|------|------|------|
```

### growth.md

```yaml
---
last_updated: null
insight_count: 0
limitation_count: 0
progress_count: 0
---

# 成长档案

## 已识别的局限性

## 观察到的进步

## 洞察记录
```
