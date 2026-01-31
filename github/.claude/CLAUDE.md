# Claude Code 配置备份仓库

本项目用于备份和迁移 Claude Code 的全局配置文件。

## 项目目的

1. **备份全局配置**：将 ~/.claude/ 下的配置同步到 system/ 目录
2. **版本控制**：通过 Git 追踪配置变更历史
3. **跨设备迁移**：换电脑时快速恢复 Claude Code 环境
4. **文档记录**：维护目录结构和恢复指南

## 目录结构

```
github/
├── .claude/                  # 项目级配置
│   ├── CLAUDE.md             # 本文件
│   └── commands/
│       └── sync-config.md    # /sync-config 命令
├── system/                   # 全局配置备份 ★
│   ├── CLAUDE.md             # 全局指令文件
│   ├── settings.json         # 全局设置
│   ├── settings.local.json   # 本地设置
│   ├── commands/             # Skill 命令
│   ├── scripts/              # Python 脚本
│   └── sync-global-config.ps1
├── CLAUDE-DIRECTORY-STRUCTURE.md   # 目录结构文档
└── CLAUDE-MIGRATION-GUIDE.md       # 恢复指南
```

## 常用操作

| 命令 | 说明 |
|------|------|
| `/sync-config` | 同步全局配置到 system/ 并更新文档 |
| `/gh-push` | 提交并推送到远程仓库 |

## 工作流程

### 日常备份
```
/sync-config  → 同步配置、检查变化、更新文档
/gh-push      → 提交推送
```

### 新设备恢复
1. 克隆本仓库
2. 让 Claude 读取 CLAUDE-MIGRATION-GUIDE.md
3. Claude 自动检查环境并执行恢复

## 注意事项

- system/ 目录是 ~/.claude/ 的镜像备份
- 全局 npm 包（如 @playwright/mcp）不在备份范围，需手动安装
- settings.local.json 恢复后需检查路径是否适配新设备
