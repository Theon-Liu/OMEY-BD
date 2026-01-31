# Sync Claude Config

同步 Claude 全局配置并更新目录结构文档。

## 参数

用户输入: $ARGUMENTS

## 任务

1. 同步全局配置到 github/system/
2. 检查目录结构变化
3. 更新 CLAUDE-DIRECTORY-STRUCTURE.md 和 CLAUDE-MIGRATION-GUIDE.md

## 执行步骤

### 1. 同步全局配置

将 ~/.claude/ 下的配置文件同步到 D:\CladueProject\github\system\：

需要同步的文件：
- CLAUDE.md（全局指令）
- settings.json（全局设置）
- settings.local.json（本地设置）
- commands/（Skill 命令目录）
- scripts/（Python 脚本目录）

```powershell
cd D:\CladueProject\github\system
powershell -ExecutionPolicy Bypass -File sync-global-config.ps1
```

### 2. 统计变化

同步后统计：
- commands/ 目录下 .md 文件数量
- scripts/ 目录下 .py 文件数量
- 对比文档中记录的数量，检查是否有变化

### 3. 扫描项目目录

扫描 D:\CladueProject\ 下的项目目录：
- 检查是否有新增项目
- 检查是否有删除项目
- 检查重要子项目变化

### 4. 更新文档

如果发现变化，更新以下文件：
- CLAUDE-DIRECTORY-STRUCTURE.md：更新目录结构和文件统计
- CLAUDE-MIGRATION-GUIDE.md：更新恢复内容说明中的数量

### 5. 输出报告

```
## 同步报告

### 配置同步
| 项目 | 状态 | 数量 |
|------|------|------|
| CLAUDE.md | ✅ | - |
| settings.json | ✅ | - |
| settings.local.json | ✅ | - |
| commands/ | ✅ | X 个 |
| scripts/ | ✅ | X 个 |

### 目录变化
- 新增项目：[列表]
- 删除项目：[列表]
- 文件数量变化：[说明]

### 文档更新
- CLAUDE-DIRECTORY-STRUCTURE.md：[已更新/无需更新]
- CLAUDE-MIGRATION-GUIDE.md：[已更新/无需更新]
```

## 选项

- 无参数：执行完整同步和检查
- `--dry-run`：仅检查，不实际同步
- `--sync-only`：仅同步配置，不更新文档
