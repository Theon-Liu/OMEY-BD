---
name: env
description: 当用户说"/env"时使用此技能
allowed-tools: Read, Bash(echo:*)
disable-model-invocation: true
---

## 任务

显示当前项目和系统的环境配置信息。

## 执行步骤

### 1. 系统环境

显示：
- 操作系统
- Node.js 版本
- Python 版本
- Docker 版本

### 2. 项目配置

查找并显示：
- `.env` 文件（隐藏敏感值）
- `package.json` 中的 scripts
- Docker Compose 配置

### 3. Claude Code 配置

显示：
- 当前工作目录
- 已配置的 MCP Servers
- 已安装的 Skills

## 输出格式

```
## 环境配置

### 系统
| 项目 | 值 |
|------|-----|
| OS | Windows |
| Node.js | vX.X.X |
| Python | X.X.X |
| Docker | X.X.X |

### 项目
- 名称: [项目名]
- 路径: [路径]
- 类型: [Node.js/Python/...]

### 环境变量 (.env)
| 变量名 | 值 |
|--------|-----|
| API_URL | https://... |
| DEBUG | true |

（敏感信息如 TOKEN、PASSWORD 显示为 ***）

### Claude Code
- MCP Servers: [列表]
- Skills: [列表]
```
