---
name: gh-pr
description: 当用户说"/gh-pr"时使用此技能
allowed-tools: Bash(git:*), Bash(gh:*), Bash(*gh.exe*)
argument-hint: [title]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

创建 Pull Request 到 GitHub。

## 执行步骤

### 1. 检查状态

```bash
git status --porcelain
```

如果有未提交更改，提示用户先提交。

### 2. 推送分支

```bash
git push -u origin HEAD
```

### 3. 创建 PR

如果提供了标题：
```bash
gh pr create --title "$ARGUMENTS" --fill
```

否则交互式创建：
```bash
gh pr create --fill
```

### 4. 完成

显示 PR 链接，询问是否在浏览器打开：
```bash
gh pr view --web
```
