## Claude Code Hooks + 飞书通知集成

- **来源**：自己实践
- **日期**：2026-02-26
- **领域**：开发工具链
- **置信度**：高（已验证可用）

### 内容

#### 三层权限系统

Claude Code 权限确认太频繁的解决方案：

1. **白名单自动放行**：`settings.json` → `permissions.allow` 列出常用安全命令（git、python、npm、docker 等），`defaultMode: "acceptEdits"` 自动批准文件编辑
2. **Haiku 智能审批**：`PreToolUse` prompt hook，不在白名单内的 Bash 命令由 Haiku 秒级判断安全性
3. **硬性拦截**：`permissions.deny` 直接拒绝破坏性命令（rm -rf、format），`permissions.ask` 对 force push 等要求手动确认

关键细节：
- 权限语法从旧版 `Bash(command:*)` 改为新版 `Bash(command *)`（冒号→空格）
- 全局 `settings.json` 和项目级 `settings.local.json` 是**合并**关系，不是覆盖
- `deny` 优先级高于 `allow`，项目级 deny 会覆盖全局 allow

#### 飞书 Webhook 通知

替代 Server酱的方案，免费无次数限制：

- 飞书群 → 添加自定义机器人 → 拿到 webhook URL
- 直接 POST JSON 即可，支持卡片消息（interactive）和纯文本（text）
- 不需要任何飞书应用权限申请

三个自动推送场景：
- **Stop**：任务完成且耗时 >2 分钟 → 推送项目名和耗时
- **Notification**（permission_prompt / idle_prompt）：Claude 等待用户确认 → 推送到飞书
- **PostToolUseFailure**：付费 API 认证/余额错误 → 推送告警

#### 与 OpenClaw 飞书集成不冲突

- OpenClaw 用飞书 WebSocket 长连接（事件订阅），是被动接收消息
- Claude Code 通知用飞书 Webhook（主动 POST），是主动发消息
- 两者完全独立，可以在不同的群里

### 应用场景

- 离开电脑时 Claude 需要确认权限，飞书手机端收到通知
- 长任务跑完后收到完成通知
- API 余额不足时及时告警

### 相关

- 配置文件：`~/.claude/settings.json`（hooks 和 permissions）
- 通知脚本：`~/.claude/hooks/notify_hook.py`
- 飞书 Webhook：`https://open.feishu.cn/open-apis/bot/v2/hook/4adbb4b8-...`
- 项目：with_openclaw（多 Agent 协作架构）
