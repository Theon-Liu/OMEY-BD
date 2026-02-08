---
name: deps
description: 当用户说"/deps"时使用此技能
allowed-tools: Bash(npm outdated:*), Bash(pip list:*), Read
disable-model-invocation: true
---

## 任务

检查项目依赖是否有可用更新。

## 执行步骤

### 1. 检测项目类型

查找：
- `package.json` - Node.js 项目
- `requirements.txt` / `pyproject.toml` - Python 项目
- `go.mod` - Go 项目

### 2. 检查依赖更新

**Node.js:**
```bash
npm outdated
```

**Python:**
```bash
pip list --outdated
```

### 3. 分析安全漏洞

**Node.js:**
```bash
npm audit
```

## 输出格式

```
## 依赖检查报告

### 项目类型
[Node.js / Python / Go]

### 可更新的依赖
| 包名 | 当前版本 | 最新版本 | 类型 |
|------|----------|----------|------|

### 安全漏洞
| 包名 | 严重程度 | 描述 |
|------|----------|------|

### 建议
[更新建议]
```
