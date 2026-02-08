---
name: gh-sync
description: 当用户说"/gh-sync"时使用此技能
allowed-tools: Bash(git:*), Bash(gh:*), Bash(*gh.exe*)
disable-model-invocation: true
---

## 任务

同步本地仓库与 GitHub 远程仓库。

## 执行步骤

### 1. 获取远程更新

```bash
git fetch origin
```

### 2. 检查状态

```bash
git status
```

### 3. 拉取更新

如果没有未提交的更改：
```bash
git pull --rebase
```

如果有未提交更改，提示用户先 commit 或 stash。

### 4. 推送本地提交

检查是否有未推送的提交：
```bash
git log origin/HEAD..HEAD --oneline
```

如果有，询问用户是否推送：
```bash
git push
```

## 注意

- 有冲突时停止并提示用户
- 推送前需要用户确认
