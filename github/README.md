# Claude Code 配置备份仓库

备份和迁移 Claude Code 全局配置，便于跨设备恢复环境。

## 目录结构

```
github/
├── system/                   # 全局配置备份 (~/.claude/ 镜像)
│   ├── CLAUDE.md             # 全局指令文件
│   ├── settings.json         # 全局设置
│   ├── settings.local.json   # 本地设置（API、代理、权限）
│   ├── commands/             # 38 个 Skill 命令
│   ├── scripts/              # 14 个 Python 脚本
│   └── sync-global-config.ps1
├── .claude/                  # 项目级配置
│   └── commands/
│       └── sync-config.md    # /sync-config 命令
├── CLAUDE-DIRECTORY-STRUCTURE.md   # 完整目录结构文档
└── CLAUDE-MIGRATION-GUIDE.md       # 恢复指南
```

## 使用方法

### 日常备份

```
/sync-config  # 同步全局配置到 system/
/gh-push      # 提交推送
```

### 新设备恢复

1. 克隆本仓库
2. 让 Claude 读取 `CLAUDE-MIGRATION-GUIDE.md`
3. Claude 自动检查环境并执行恢复

## 注意事项

- `system/` 是 `~/.claude/` 的镜像，恢复时复制回去即可
- 全局 npm 包（如 @playwright/mcp）需手动安装
- `settings.local.json` 恢复后需检查路径是否适配新设备
