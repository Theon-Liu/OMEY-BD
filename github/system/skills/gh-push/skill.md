---
name: gh-push
description: 当用户说"/gh-push"时使用此技能
allowed-tools: Bash(git:*), Bash(gh:*), Bash(*gh.exe*), Bash(powershell*)
argument-hint: <commit message>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

快速提交所有更改并推送到 GitHub。

## 执行步骤

### 0. 同步全局配置

每次推送前，先同步全局配置到备份仓库：

```powershell
powershell -ExecutionPolicy Bypass -File "D:\CladueProject\github\system\sync-global-config.ps1"
```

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
