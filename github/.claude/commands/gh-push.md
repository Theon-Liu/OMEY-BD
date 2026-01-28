---
allowed-tools: Bash(git:*), Bash(gh:*), Bash(*gh.exe*)
description: 快速提交并推送到 GitHub
argument-hint: <commit message>
---

## 参数

用户输入: $ARGUMENTS

## 任务

快速提交所有更改并推送到 GitHub。

## 执行步骤

### 1. 查看更改

```bash
git status -sb
git diff --stat
```

### 2. 暂存更改

```bash
git add -A
```

### 3. 提交

使用用户提供的消息，如果没有则根据更改生成：
```bash
git commit -m "$ARGUMENTS"
```

### 4. 推送

```bash
git push
```

## 输出

显示提交的文件和推送结果。
