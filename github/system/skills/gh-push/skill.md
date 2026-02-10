---
name: gh-push
description: 当用户说"/gh-push"时使用此技能
allowed-tools: Bash(git:*), Bash(gh:*), Bash(*gh.exe*), Bash(powershell*)
argument-hint: <commit message>
---

## 参数

用户输入: $ARGUMENTS

## 任务

按项目拆分提交所有更改并推送到 GitHub。

## 执行步骤

### 0. 同步全局配置

```powershell
powershell -ExecutionPolicy Bypass -File "D:\CladueProject\github\system\sync-global-config.ps1"
```

### 1. 查看更改

```bash
git status -sb
git diff --stat
```

### 2. 按项目分组提交

**核心逻辑**：不要 `git add -A` 一次性暂存。而是：

1. 用 `git status --porcelain` 获取所有变更文件列表
2. 按**顶层目录**分组（如 `Recording/`、`AIParadigm/`、`api_switch/`）
   - 根目录下的文件（如 `.obsidian/`）归为 "misc" 组
3. 对每个分组：
   a. `git add` 该组的所有文件
   b. 分析该组的变更内容，生成针对性的 commit message
   c. `git commit` 该组
4. commit message 格式：`[项目名] 变更摘要`
   - 例：`[Recording] 添加录音归档和 MCP 配置`
   - 例：`[api_switch] 优化项目配置显示，区分子项目路径`
   - misc 组：`[misc] 更新 workspace 配置`

**注意事项**：
- 如果用户提供了 $ARGUMENTS，仅在只有一个分组时使用它作为 message
- 多个分组时必须自动生成各自的 message，忽略用户参数
- 每个 commit message 末尾加 `Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>`
- 文件路径含中文/空格时用双引号包裹

### 3. 推送

```bash
git push
```

## 输出

按组显示每个 commit 的项目名、文件数和 message，最后显示推送结果。
