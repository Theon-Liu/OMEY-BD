---
name: gh-status
description: 当用户说"/gh-status"时使用此技能
allowed-tools: Bash(git:*), Bash(gh:*), Bash(*gh.exe*)
disable-model-invocation: true
---

## 任务

查看当前仓库的 GitHub 状态，包括本地变更、远程同步、PR 和 Issue。

## 执行步骤

### 1. 检查本地状态

```bash
git status -sb
```

### 2. 检查远程同步

```bash
git fetch origin
git log --oneline HEAD..origin/HEAD 2>nul || git log --oneline HEAD..origin/main 2>nul || git log --oneline HEAD..origin/master
```

### 3. 列出 PR

```bash
gh pr list --limit 5
```

### 4. 列出 Issue

```bash
gh issue list --limit 5
```

## 输出格式

```
## 仓库状态

### 本地更改
[git status 结果]

### 远程同步
- 领先/落后 X 个提交

### Pull Requests
[PR 列表]

### Issues
[Issue 列表]
```
