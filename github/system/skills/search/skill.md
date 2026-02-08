---
name: search
description: 当用户说"/search"时使用此技能
allowed-tools: Grep, Read, Glob
argument-hint: <keyword> [path]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

在项目代码中搜索指定关键词。

## 执行步骤

### 1. 解析参数

- 第一个参数：搜索关键词
- 第二个参数（可选）：搜索路径，默认当前目录

### 2. 执行搜索

搜索所有代码文件，排除：
- `node_modules/`
- `.git/`
- `dist/` / `build/`
- 二进制文件

### 3. 整理结果

按文件分组显示匹配结果。

## 输出格式

```
## 搜索结果: "$ARGUMENTS"

### 统计
- 匹配文件: X 个
- 匹配行数: X 行

### 详细结果

#### file1.ts
- 行 10: [匹配内容]
- 行 25: [匹配内容]

#### file2.js
- 行 5: [匹配内容]
```

## 示例

- `/search handleError` - 搜索 handleError
- `/search TODO src/` - 在 src 目录搜索 TODO
