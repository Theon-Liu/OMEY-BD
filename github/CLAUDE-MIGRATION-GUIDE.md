# Claude Code 配置恢复指南

本文档供 Claude 在新设备上读取，**主动检查环境状态**并向用户报告结果。

---

## 自动检查任务

当用户在新设备上启动 Claude Code 并读取此文档时，**主动执行以下检查**并汇报结果：

### 检查项目

#### 必需项（缺失则自动修复）
- 配置文件：CLAUDE.md、commands/、scripts/、settings.local.json
- Playwright MCP：@playwright/mcp、playwright、Chromium 浏览器

#### 可选项（缺失则询问用户）
- Docker Desktop：n8n 等容器化服务需要，但不是所有场景必需

### 汇报格式

检查完成后，向用户输出如下报告：

```
## 环境检查报告

### 配置文件
| 检查项 | 状态 | 说明 |
|--------|------|------|
| CLAUDE.md | ✅/❌ | 全局指令文件 |
| commands/ | ✅/❌ | 自定义命令 (数量) |
| scripts/ | ✅/❌ | Python 脚本 (数量) |

### 全局依赖
| 检查项 | 状态 | 版本 |
|--------|------|------|
| @playwright/mcp | ✅/❌ | 版本号 |
| playwright | ✅/❌ | 版本号 |
| Chromium | ✅/❌ | 版本号 |

### 开发环境
| 检查项 | 状态 | 版本 |
|--------|------|------|
| Node.js | ✅/❌ | 版本号 |
| Python | ✅/❌ | 版本号 |
| Git | ✅/❌ | 版本号 |
| Docker | ✅/❌ | 版本号（可选） |

### 需要处理的项目
- 必需项：[自动修复或给出命令]
- 可选项：[询问用户是否需要安装]
```

### 交互原则

1. **必需项缺失**：直接修复或给出修复命令
2. **可选项缺失**：询问用户是否需要，说明用途，让用户决定
3. **不要假设**：不确定用户是否需要某功能时，主动询问

---

## 恢复任务

当检查发现缺失项，或用户要求恢复配置时，按以下步骤执行：

### 步骤 1：确认备份位置

备份文件位于当前仓库的 `system/` 目录：

```
github/system/
├── CLAUDE.md              # 全局指令文件
├── settings.json          # 全局设置
├── settings.local.json    # 环境变量和权限配置
├── commands/              # 38个自定义 Skill 命令
├── scripts/               # Python 工具脚本
├── export-sessions.ps1    # 会话导出脚本
└── sync-global-config.ps1 # 同步脚本（用于备份时同步配置）
```

### 步骤 2：执行恢复

将备份文件复制到用户的 `~/.claude/` 目录：

```powershell
$src = "<当前仓库路径>\system"
$dst = "$env:USERPROFILE\.claude"

Copy-Item "$src\CLAUDE.md" "$dst\CLAUDE.md" -Force
Copy-Item "$src\settings.json" "$dst\settings.json" -Force
Copy-Item "$src\settings.local.json" "$dst\settings.local.json" -Force
Copy-Item "$src\commands" "$dst\commands" -Recurse -Force
Copy-Item "$src\scripts" "$dst\scripts" -Recurse -Force
```

### 步骤 3：清理 settings.local.json

恢复后必须检查并清理 `settings.local.json`：

1. **检查旧用户名路径**：搜索包含 `C:\Users\Theon` 的权限条目
2. **删除特定路径权限**：移除针对旧电脑特定目录的权限
3. **保留通用权限**：只保留使用通配符 `*` 的通用规则

推荐的精简权限配置：

```json
{
  "permissions": {
    "allow": [
      "Bash(cmd.exe:*)",
      "Bash(powershell.exe:*)",
      "Bash(powershell -Command:*)",
      "Bash(docker:*)",
      "Bash(python:*)",
      "Bash(node:*)",
      "Bash(npm:*)",
      "Bash(npx:*)",
      "Bash(git:*)",
      "Bash(dir:*)",
      "Bash(ls:*)",
      "WebSearch",
      "WebFetch(domain:github.com)"
    ]
  }
}
```

### 步骤 4：恢复 Node.js 全局依赖

配置文件恢复后，还需要安装 MCP 服务器等全局依赖：

```powershell
# 安装 Playwright MCP（浏览器自动化）
npm install -g @playwright/mcp

# 安装 Playwright 命令行工具
npm install -g playwright

# 下载 Chromium 浏览器（约 280MB）
npx playwright install chromium
```

**说明**：全局 npm 包存储在 `%APPDATA%\npm\node_modules`，不会随配置文件备份，需要在新设备上重新安装。

### 步骤 5：验证恢复结果

执行以下命令验证：

```powershell
# 检查配置文件是否存在
Test-Path "$env:USERPROFILE\.claude\CLAUDE.md"
Test-Path "$env:USERPROFILE\.claude\commands"
Test-Path "$env:USERPROFILE\.claude\scripts"

# 统计命令数量
(Get-ChildItem "$env:USERPROFILE\.claude\commands\*.md").Count

# 列出脚本目录
Get-ChildItem "$env:USERPROFILE\.claude\scripts" -Directory

# 检查全局 npm 包
npm list -g --depth=0
```

### 步骤 6：测试 Playwright MCP

```powershell
# 测试截图功能
npx playwright screenshot https://www.baidu.com test.png

# 测试打开浏览器（会弹出窗口）
npx playwright open https://www.baidu.com
```

---

## 恢复内容说明

### 配置文件（随仓库备份，位于 github/system/）

| 项目 | 数量 | 说明 |
|------|------|------|
| CLAUDE.md | 1 | 全局指令（工作约束、环境信息、脚本库索引） |
| settings.json | 1 | 全局设置 |
| settings.local.json | 1 | 环境变量、代理、权限配置 |
| commands/ | 38 | 自定义命令（/gh-push, /n8n-logs, /fetch 等） |
| scripts/ | 14 | Python 脚本（Excel、PDF、数据转换、工具） |

### 全局依赖（需重新安装）

| 包名 | 用途 | 安装命令 |
|------|------|----------|
| @playwright/mcp | 浏览器自动化 MCP 服务器 | `npm i -g @playwright/mcp` |
| playwright | Playwright 命令行工具 | `npm i -g playwright` |
| Chromium | 浏览器引擎 | `npx playwright install chromium` |

---

## 注意事项

1. **用户名变化**：新电脑用户名可能与旧电脑不同，需更新相关路径
2. **代理配置**：确认 `HTTP_PROXY` 和 `HTTPS_PROXY` 端口与当前代理一致
3. **重启生效**：配置恢复后建议用户重启 Claude Code
4. **全局依赖不备份**：npm 全局包存储在系统目录，不随配置备份，需手动重装
5. **可选依赖询问**：Docker 等非必需依赖缺失时，询问用户是否需要安装，不要自动安装

---

## 常见问题

### Q: Playwright MCP 不工作？

**原因**：全局 npm 包和浏览器引擎需要单独安装，不包含在配置备份中。

**解决**：
```powershell
npm install -g @playwright/mcp playwright
npx playwright install chromium
```

### Q: 如何验证 MCP 是否正常？

```powershell
# 测试截图
npx playwright screenshot https://www.baidu.com test.png
```

### Q: 如何定期备份全局配置？

在 `github/system/` 目录下运行同步脚本：
```powershell
cd D:\CladueProject\github\system
powershell -ExecutionPolicy Bypass -File sync-global-config.ps1
```

---

*最后更新: 2026-01-31*
