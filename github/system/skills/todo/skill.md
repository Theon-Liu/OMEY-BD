---
name: todo
description: 当用户说"/todo"时使用此技能
allowed-tools: Grep, Read
argument-hint: [path]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

扫描项目代码中的 TODO、FIXME、HACK、XXX 等注释。

## 执行步骤

### 1. 搜索 TODO 注释

在指定路径（默认当前目录）搜索：
- `TODO`
- `FIXME`
- `HACK`
- `XXX`
- `BUG`

### 2. 按类型分类

将找到的注释按类型分组。

### 3. 按文件整理

列出每个文件中的待办事项。

## 输出格式

```
## TODO 扫描报告

### 统计
- TODO: X 个
- FIXME: X 个
- HACK: X 个

### 详细列表

#### TODO
| 文件 | 行号 | 内容 |
|------|------|------|

#### FIXME
| 文件 | 行号 | 内容 |
|------|------|------|
```

## 示例

- `/todo` - 扫描当前项目
- `/todo src/` - 只扫描 src 目录
