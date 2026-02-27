# OpenClaw + Claude Code 多 Agent 协作系统 技术文档

> 记录时间：2026-02-09 ~ 2026-02-26
> 作者：TheOne
> 平台版本：OpenClaw 2026.2.24

## 1. 系统总览

Mac Mini 上运行 OpenClaw 平台，作为 24/7 AI Agent 中枢。Windows 上运行 Claude Code，作为开发侧 AI 助手。两者通过 GitHub 做信息中转，形成互补：

```
┌─────────────────────────────────────────────────────┐
│                    Mac Mini (本地)                    │
│  ┌──────────┐  ┌──────────┐  ┌────────┐  ┌────────┐ │
│  │ Matrix🔮 │  │  xinye   │  │qianhong│  │ yanxu  │ │
│  │  admin   │  │  admin   │  │trusted │  │ basic  │ │
│  └────┬─────┘  └────┬─────┘  └───┬────┘  └───┬────┘ │
│       └──────────────┴────────────┴───────────┘      │
│                    OpenClaw Gateway                   │
│                    ↕ WebSocket                        │
│                    飞书 IM                             │
└──────────────┬───────────────────────────────────────┘
               │ SSH Tunnel (18790→18789)
┌──────────────▼───────────────────────────────────────┐
│              阿里云 ECS (106.14.38.162)               │
│  main / searcher / collector / monitor / mailer      │
└──────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────┐
│                 Windows (开发机)                       │
│  Claude Code ←→ GitHub ←→ OpenClaw for-claude/       │
└──────────────────────────────────────────────────────┘
```

## 2. 多 Agent 架构

### 2.1 Agent 配置

| Agent | 模型 | 权限层级 | 飞书绑定 | 用途 |
|-------|------|---------|---------|------|
| Matrix 🔮 | claude-opus-4-6 | admin | TheOne | 全能主 Agent，系统管理 |
| xinye | claude-opus-4-6 | admin | — | 美股生物医药分析（财富密码系统） |
| qianhong | claude-sonnet-4-5 | trusted | XinYeWang | 对接女朋友的日常需求 |
| yanxu | claude-sonnet-4-5 | basic | 其他用户 | 基础对话和搜索 |

### 2.2 权限层级

```
admin    → 全部能力（shell、安全技能、文件操作、搜索、浏览器）
trusted  → 无 shell、无安全技能，其余可用
basic    → 仅对话 + 搜索
```

### 2.3 跨 Agent 通信

各 Agent workspace 下有 `INBOX.md`，写入消息后对方下次启动时读取。无实时通信，异步消息模式。

### 2.4 Session 管理

- 每个飞书对话独立 session
- transcript 过大时自动压缩（否则 API 返回 400）
- session 防爆机制：定期检查 transcript 大小

## 3. 搜索能力矩阵

统一入口 `scripts/search_matrix.py`，分轻/重两级策略。

### 3.1 引擎清单

| 引擎 | 类型 | 代理 | 费用 | 适用场景 |
|------|------|------|------|---------|
| web_search | 内置 | 不需要 | 免费 | 英文通用搜索 |
| Brave Search | API | 需要 | 付费 | 英文深度搜索 |
| SerpAPI | API | 直连 | 付费(250次/月) | 中文搜索、site 限定 |
| Tavily | API | 需要 | 付费 | WebSearch 备选 |
| Firecrawl | API | 需要 | 付费 | SPA 页面抓取 |
| GitHub | CLI | 不需要 | 免费 | 技术调研 |
| WeChat/Sogou | 爬虫 | 不需要 | 免费 | 微信公众号搜索 |

### 3.2 搜索策略

```
轻量搜索（日常问答）：
  web_search → 不够再加 Brave/SerpAPI

重度搜索（深度调研）：
  并行发起 3+ 引擎 → 交叉验证 → 综合报告

降级链路：
  WebSearch 3次无结果 → SerpAPI → Brave → Tavily
  API 报错(401/403/429) → 立即切换，不等3次
  中文内容 → 跳过 WebSearch，直接 SerpAPI
```

## 4. 自动化体系（9 个 Cron 任务）

| 任务 | 频率 | 功能 | 依赖 |
|------|------|------|------|
| 超级助理系统 | 每日 7:15 | 晨间汇报、日程提醒 | API |
| AI 进化系统 | 每日 7:00 | 8 维度自评打分（满分 160） | API |
| 记忆整理 | 每日 23:00 | 清理过期记忆、归档 | API |
| 自愈巡检 | 每 30 分钟 | 检查 gateway/agent 健康，自动重启 | API |
| 每日 Git 推送 | 每日 1:00 | workspace 变更 push 到 GitHub | 网络 |
| 美股财富密码 | 每日 16:00(LA) | xinye 执行美股生物医药分析 | API + 代理 |
| 小红书 session 保活 | 每周三 10:00 | 防止 xhs_tool.py cookie 过期 | 浏览器 |
| API/Cookie 巡检 | 周一/四 9:00 | 检查各平台凭证有效性 | API |
| 每周社区学习 | 周一 10:00 | 学习 OpenClaw 社区新功能 | API |

进化评分体系（8 维度，每维度 20 分，满分 160）：
- 当前得分：124/160（S 级）
- 满分维度：记忆系统、自动化、知识库

## 5. 飞书深度集成

### 5.1 连接方式

WebSocket 长连接，非轮询。gateway 启动后自动建立，断线自动重连。

### 5.2 能力

- 130 项飞书权限（几乎全开）
- 文本/图片/富文本/交互卡片消息收发
- 图片处理：飞书图片需先通过 API 下载再传给模型（不能直接用 URL）
- 多 Agent 绑定：通过 peer ID 匹配不同飞书用户到不同 Agent

### 5.3 常见问题

| 症状 | 原因 | 排查 |
|------|------|------|
| 飞书不回复 | API 余额不足 | 查 `gateway.err.log`，看 403 预扣费失败 |
| 飞书不回复 | 网络不可达 | 查 ENETUNREACH，检查代理和路由表 |
| 回复截断 | session transcript 过大 | API 返回 400，需压缩 session |

## 6. 云端 ECS 混合部署

### 6.1 架构

```
Mac Mini (本地)                    阿里云 ECS (106.14.38.162)
├── 需要代理的任务                  ├── 国内 API 直连任务
├── 飞书 IM 交互                   ├── 邮件发送 (163 SMTP)
├── 浏览器自动化                    ├── 数据采集
└── SSH Tunnel Client              └── SSH Tunnel Server
    端口 18790 ──────────────────────→ 端口 18789
```

### 6.2 云端 Agent

5 个：main / searcher / collector / monitor / mailer
分工明确，避免本地代理瓶颈。

## 7. Claude Code ↔ OpenClaw 双向协作

### 7.1 协作模式

| 维度 | Claude Code (Windows) | OpenClaw/Matrix (Mac Mini) |
|------|----------------------|---------------------------|
| 擅长 | 代码开发、文件编辑、项目搭建 | 24/7 自动化运行、飞书交互、定时任务 |
| 运行时 | 按需启动 | 持续运行 |
| 交互方式 | 终端 CLI | 飞书消息 |
| 知识存储 | ~/.claude/evolution/ | ~/.openclaw/workspace/ |

### 7.2 信息中转

```
Matrix 写入 → open-claw/for-claude/ → git push → Claude Code git pull 读取
Claude Code 写入 → evolution/ → git push → Matrix 每日 git pull 同步
```

GitHub 作为双向信息中转站，每日自动同步。

## 8. 安全体系

### 8.1 clawsec 安全套件

4 个安全技能，仅 admin 权限 Agent 可用：
- 进程管理（查看/终止）
- 文件权限操作
- 网络诊断
- 系统级配置修改

### 8.2 API Provider 管理

6 个 API Provider 配置（openclaw.json）：
- 主力：lvis 系列（lvis / lvis-qianqian / lvis-liubo / lvis-xinren / lvis-4）
- 备选：fucheers 系列（fucheers-2）

余额耗尽时需手动切换 provider 或添加新 key。

## 9. 网络架构与代理

### 9.1 Mac Mini 网络

```
en0 = Ethernet, en1 = Wi-Fi
默认网关: 192.168.110.1
V2RayXS: HTTP 8001, SOCKS5 1081
```

### 9.2 代理模式对比

| 模式 | 原理 | 风险 |
|------|------|------|
| PAC | 按规则分流，不改路由表 | 低，推荐使用 |
| TUN | 虚拟网卡接管全部流量，修改路由表 | 高，关闭后不恢复默认路由 |
| Global | 全部走代理 | 中，国内访问变慢 |

### 9.3 已知风险

- TUN 模式关闭后会删除默认路由 → 除局域网外全部不可达
- 修复：`sudo route add default 192.168.110.1`
- DNS 污染：本地解析 google.com 等会得到假 IP
- curl 测试代理必须用 `--socks5-hostname`（远端 DNS）

## 10. 运维经验总结

### 10.1 连锁故障模式

```
代理断 → API 不可达 → Agent 全部报错 → Cron 级联超时
       → openclaw 疯狂重试 → GB 级 xray 日志
       → 飞书 WebSocket 断连
```

自愈系统也救不了，因为自愈本身也要调 API。这是单点故障。

### 10.2 排查清单

1. `netstat -rn` — 默认路由是否存在
2. `curl --socks5-hostname 127.0.0.1:1081 https://www.google.com` — 代理是否通
3. `cat ~/.openclaw/logs/gateway.err.log | tail -20` — gateway 错误
4. `ps aux | grep xray` — xray 进程数是否正常（应该只有 1 个）
5. xray 日志级别是否为 warning（debug 会产生 GB 级日志）

### 10.3 远程修复

Mac Mini 开启「远程登录」后，Windows 可 SSH 修复：
```bash
ssh theon@192.168.110.34
export PATH=/opt/homebrew/bin:$PATH  # SSH 环境不含 homebrew PATH
```

## 11. Claude Code 权限与通知体系

### 11.1 三层权限系统

解决 Claude Code 权限确认频繁的问题，配置在 `~/.claude/settings.json`：

```
第1层：白名单自动放行
  permissions.allow → 34 条安全命令（git/python/npm/docker 等）
  defaultMode: "acceptEdits" → 文件编辑自动批准

第2层：Haiku 智能审批
  PreToolUse prompt hook → 不在白名单的 Bash 命令由 Haiku 秒级判断安全性

第3层：硬性拦截
  permissions.deny → rm -rf/format 等破坏性命令直接拒绝
  permissions.ask → force push 等要求手动确认
```

关键细节：
- 权限语法：新版 `Bash(command *)` 用空格，旧版 `Bash(command:*)` 用冒号
- 全局 `settings.json` 和项目级 `settings.local.json` 是**合并**关系，deny 优先级最高
- 已批量清理 28 个项目的 `settings.local.json`，移除冗余规则（~870 条）

### 11.2 飞书 Webhook 通知

替代 Server酱，免费无次数限制。配置在 `~/.claude/hooks/notify_hook.py`。

| 事件 | Hook | 触发条件 |
|------|------|---------|
| 任务完成 | Stop | 耗时 >2 分钟时推送项目名和耗时 |
| 等待确认 | Notification | permission_prompt / idle_prompt 时推送 |
| 命令失败 | PostToolUseFailure | API 认证/余额错误时推送告警 |

与 OpenClaw 飞书集成不冲突：
- OpenClaw = WebSocket 长连接（被动接收消息）
- Claude Code = Webhook POST（主动发消息）
- 两者完全独立，可在不同群

## 12. 远程审批方案调研

### 12.1 PermissionRequest Hook

Claude Code 在权限对话框弹出时触发 `PermissionRequest` hook：

**输入**（stdin JSON）：
```json
{
  "hook_event_name": "PermissionRequest",
  "tool_name": "Bash",
  "tool_input": { "command": "npm install express" },
  "permission_suggestions": [{ "type": "toolAlwaysAllow", "tool": "Bash" }]
}
```

**输出决策**：

| behavior | 效果 | 附加字段 |
|----------|------|---------|
| `allow` | 自动批准 | `updatedInput`（改命令）、`updatedPermissions`（加永久规则） |
| `deny` | 拒绝执行 | `message`（原因）、`interrupt`（是否停止 Claude） |
| `ask` | 回退到手动确认 | 无 |

超时：command 类型默认 600 秒（10 分钟），足够等待远程审批。
限制：headless 模式（`-p`）下不触发，需用 PreToolUse 替代。

### 12.2 飞书卡片回调限制

**Webhook 机器人不支持按钮回调**，只能做 URL 跳转。
要实现"同意/拒绝"按钮回调，必须用飞书应用机器人 + 配置卡片回调 URL + 公网 HTTP 服务。

完整飞书方案架构：
```
Claude Code 权限弹窗
  → PermissionRequest hook
  → 发送飞书交互卡片（同意/拒绝按钮）
  → 用户手机点击按钮
  → 飞书回调到 ECS 服务端
  → 服务端写入响应
  → hook 脚本轮询到响应，输出 allow/deny
  → Claude Code 继续/停止
```

需要：飞书应用（已有）+ ECS 回调服务 + hook 脚本与 ECS 间通信。

### 12.3 实现方案：飞书应用 + ECS 审批服务

采用飞书应用机器人 + 阿里云 ECS 自建回调服务，实现手机端远程审批：

```
Windows (Claude Code)                    阿里云 ECS (106.14.38.162:9800)
permission_hook.py                       approval_server.py (Flask)
  1. POST /api/request ──────────────→   接收请求 → 飞书 API 发卡片
  2. GET /api/result/:id 轮询 ←───────   存储 pending 状态
                                         POST /api/feishu/callback ← 飞书按钮回调
                                         更新状态 → 轮询返回结果
```

组件：
- `~/.claude/hooks/permission_hook.py` — PermissionRequest hook，POST 到 ECS 后轮询
- `ECS ~/approval-server/approval_server.py` — Flask 服务，飞书卡片发送 + 回调处理
- 飞书应用 `cli_a903d3c1d0719bc2` — 发送交互卡片，接收按钮回调
- 降级策略：ECS 不可达/超时 → exit(1) → 回退到 CLI 手动确认

### 12.4 社区远程审批项目（参考）

| 项目 | 通知渠道 | 地址 |
|------|---------|------|
| claude-remote-approver | ntfy.sh | github.com/yuuichieguchi/claude-remote-approver |
| owl-afk | Telegram Bot | github.com/pkronstrom/owl-afk |
| remoteCC | 浏览器 UI | github.com/cducote/remoteCC |

### 12.5 部署指南

#### 步骤 1：飞书开发者后台配置

应用：`cli_a903d3c1d0719bc2`（宁波智颍科技）

1. 进入 [飞书开放平台](https://open.feishu.cn/app) → 选择应用
2. 添加能力 → 机器人
3. 权限管理 → 搜索并开通 `im:message:send_as_bot`
4. 事件与回调 → 卡片回调地址：`http://106.14.38.162:9800/api/feishu/callback`
5. 将机器人拉入目标群 → 获取 chat_id：
   ```bash
   # 获取 token
   curl -X POST 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal' \
     -H 'Content-Type: application/json' \
     -d '{"app_id":"cli_a903d3c1d0719bc2","app_secret":"TnVYLyEhHrPwp6l1uK5YHhwjj5dcYGMS"}'
   # 列出群
   curl 'https://open.feishu.cn/open-apis/im/v1/chats' \
     -H 'Authorization: Bearer <token>'
   ```
6. 记录 chat_id，后续配置到 ECS 环境变量

#### 步骤 2：ECS 部署

```bash
ssh root@106.14.38.162

# 创建目录
mkdir -p ~/approval-server && cd ~/approval-server

# 上传 approval_server.py（从本地 scp）
# scp approval_server.py root@106.14.38.162:~/approval-server/

# 安装依赖
pip install flask requests

# 创建 systemd 服务
cat > /etc/systemd/system/approval-server.service << 'EOF'
[Unit]
Description=Claude Code Approval Server
After=network.target

[Service]
Type=simple
WorkingDirectory=/root/approval-server
Environment=FEISHU_CHAT_ID=<替换为实际chat_id>
Environment=APPROVAL_SECRET=claude-approval-2026
ExecStart=/usr/bin/python3 approval_server.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now approval-server
systemctl status approval-server
```

#### 步骤 3：阿里云安全组

ECS 控制台 → 安全组 → 入方向规则 → 添加：
- 端口：9800/9800
- 协议：TCP
- 授权对象：0.0.0.0/0（或限制为家庭 IP）

#### 步骤 4：验证

```bash
# 健康检查
curl http://106.14.38.162:9800/health

# 模拟审批请求
curl -X POST http://106.14.38.162:9800/api/request \
  -H 'Authorization: Bearer claude-approval-2026' \
  -H 'Content-Type: application/json' \
  -d '{"tool_name":"Bash","tool_input":{"command":"npm test"},"project":"test"}'
```

### 12.6 排查记录：hook 输出格式问题（2026-02-26）

#### 问题现象

飞书收到审批卡片 → 点击"批准" → ECS 状态更新为 approved → 但 Claude Code 权限弹窗不消失，用户仍需手动点 Yes。

#### 排查过程（约 20 轮对话）

1. **初始怀疑飞书回调格式** — 发现回调数据嵌套在 `event.action` 而非顶层 `action`，修复 approval_server.py
2. **代理干扰** — hook 脚本继承了 Claude Code 的 `HTTP_PROXY` 环境变量，导致连 ECS 走了代理。修复：清除代理 + `proxies={"http": None}`
3. **项目级 settings 缺失** — `with_openclaw/.claude/settings.local.json` 缺少 `defaultMode`，导致行为与全局不一致
4. **反复误判** — 多次误以为命令被自动通过，实际是用户手动点击（因为 hook 无效回退到手动模式）
5. **根因定位** — 通过 GitHub issue #19298 发现 hook 输出格式错误

#### 根因：hook 输出格式

Claude Code `PermissionRequest` hook 的输出格式有严格要求，文档未充分说明：

```
错误格式（被静默忽略）：
  {"decision": "allow"}

正确格式：
  {"hookSpecificOutput":{"hookEventName":"PermissionRequest","decision":{"behavior":"allow"}}}
```

deny 同理，需包裹在 `hookSpecificOutput` 中。

#### 关键机制

- 权限弹窗与 hook 执行是**并行**的
- hook 返回正确格式 → 弹窗自动消失
- hook 返回错误格式 → 被忽略 → 弹窗留在原地等手动操作
- hook exit(1) → 回退到手动确认（降级设计）

#### 修复

`~/.claude/hooks/permission_hook.py` 第 107-129 行，将输出改为 `hookSpecificOutput` 包裹格式。

参考：https://github.com/anthropics/claude-code/issues/19298

### 12.7 飞书富交互升级（2026-02-26）

#### 问题

原审批系统对所有工具统一显示"批准/拒绝"按钮，但 `AskUserQuestion`（选择选项）和 `ExitPlanMode`（确认计划）需要的是用户的具体回答，不是简单的权限审批。同时飞书卡片中文内容显示为 surrogate escape 乱码。

#### 解决方案

**1. 中文乱码修复**

`permission_hook.py` 添加 Windows UTF-8 强制编码：
```python
if sys.platform == "win32":
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
```

**2. 分类卡片模板**

`approval_server.py` 根据工具类型生成不同飞书卡片：

| 工具 | 卡片模板 | 颜色 | 按钮 |
|------|---------|------|------|
| `AskUserQuestion` | `build_ask_user_card` | 蓝色 | 每个选项独立按钮 + 取消 |
| `ExitPlanMode` / `EnterPlanMode` | `build_exit_plan_card` | 绿色 | 执行计划 / 取消 |
| 其他工具 | `build_default_card` | 橙色 | 批准 / 永久允许 / 拒绝 |

**3. AskUserQuestion 卡片设计**

选项描述放在 markdown 文本中完整展示，按钮只显示"序号.短label"：
```
问题 1: 你想怎么处理？

1. 白名单跳过: 把工具加入白名单，不触发远程审批...
2. 飞书富交互: 增强审批系统，识别工具类型...
3. 先白名单后增强: 先快速解决当前问题...

[1. 白名单跳过] [2. 飞书富交互] [3. 先白名单后增强]
[取消/跳过]
```

**4. 选择结果传回机制**

PermissionRequest hook 只能返回 allow/deny，无法直接传回选择。采用 workaround：

```
用户点击选项 → 回调 action=select_option
  → 服务端记录 status=selected + user_choice
  → hook 轮询到 selected
  → 返回 deny + message "用户通过飞书远程选择了: XXX"
  → Claude 收到消息，按选择继续执行
```

#### 技术限制

- PermissionRequest 的 `decision` 只支持 allow/deny/ask，无法传回结构化数据
- 选择结果通过 deny message 传回是 workaround，依赖 Claude 正确理解消息语义
- headless 模式（`-p`）不触发 PermissionRequest，此方案不适用

## 13. Claude Code ↔ OpenClaw 深度协作调研（2026-02-26）

### 13.1 调研背景

现状：两者通过 GitHub 做异步信息中转（每日 git push/pull），协作延迟高。目标：探索更频繁、更实时的协作方式。

### 13.2 OpenClaw 对外接口能力

**API 调用记录**：
- `[API调用] Tavily | 查询: OpenClaw AI agent platform API CLI | 状态: 200 OK | 结果: 8 条`

**发现**：

| 接口类型 | 地址/命令 | 能力 |
|---------|----------|------|
| CLI | `openclaw` | 完整命令行工具，支持 agent/gateway/channels/models 管理 |
| API | Apify 托管版 | [apify.com/agentify/openclaw-assistant/api](https://apify.com/agentify/openclaw-assistant/api) |
| GitHub | [github.com/openclaw/openclaw](https://github.com/openclaw/openclaw) | 开源仓库，232k stars |
| 文档 | [docs.openclaw.ai/cli](https://docs.openclaw.ai/cli) | CLI 完整参考 |

**关键 CLI 命令**：
```bash
openclaw agent           # 执行单次 agent turn
openclaw message         # 发送/接收消息
openclaw gateway start   # 启动 WebSocket 网关
openclaw webhook         # Webhook 管理（Gmail Pub/Sub 等）
openclaw system          # 系统事件管理
```

**结论**：OpenClaw 有完整的 CLI 和 API，可被外部程序调用。

### 13.3 Claude Code 外部触发机制

**API 调用记录**：
- `[API调用] Brave Search | 查询: Claude Code webhook API external trigger | 状态: 200 OK | 结果: 4 条`

**发现**：

Claude Code 支持 [Hooks 系统](https://code.claude.com/docs/en/hooks-guide)，可在生命周期关键点执行自定义脚本：

| 事件 | 触发时机 | 用途 |
|------|---------|------|
| `SessionStart` | 会话开始/恢复/compact | 注入上下文 |
| `PreToolUse` | 工具调用前 | 拦截/修改命令 |
| `PostToolUse` | 工具调用后 | 自动格式化、日志 |
| `PermissionRequest` | 权限弹窗 | 远程审批 |
| `Notification` | 需要输入时 | 桌面/远程通知 |
| `Stop` | 任务完成时 | 验证、通知 |
| `ConfigChange` | 配置变更 | 审计 |

**三种 Hook 类型**：
1. `command` — 执行 shell 命令
2. `prompt` — 单轮 LLM 判断（Haiku）
3. `agent` — 多轮 subagent 验证

**外部触发限制**：
- Claude Code 本身没有 webhook/API 被外部触发
- 只能通过 hooks 在特定事件时执行外部调用
- 无法像 OpenClaw 那样被消息驱动

### 13.4 多 Agent 协作协议

**API 调用记录**：
- `[API调用] Tavily | 查询: AI agent to agent communication protocol | 状态: 200 OK | 结果: 8 条`

**主流协议对比**：

| 协议 | 提出方 | 定位 | 适用场景 |
|------|-------|------|----------|
| **MCP** | Anthropic | 工具集成标准 | LLM ↔ 工具/数据源 |
| **A2A** | Google | Agent 间通信 | 多 Agent 协作 |
| **ANP** | 中国主导 | 去中心化 P2P | 跨组织 Agent 网络 |
| **LMOS** | Eclipse | 企业多 Agent OS | Kubernetes 部署 |
| **AITP** | NEAR | 安全交易 | Agent 支付/交易 |

**MCP 远程服务器**：
- 支持 Custom Connectors 连接远程 MCP 服务器
- 可通过 OAuth/API Key 认证
- Claude.ai 网页版已原生支持

### 13.5 MCP 桥接方案

**API 调用记录**：
- `[API调用] Tavily | 查询: MCP server remote agent bridge Claude Code | 状态: 200 OK | 结果: 8 条`

**可用方案**：

| 方案 | 说明 | 地址 |
|------|------|------|
| **Claude Code MCP Server** | 将 Claude Code 作为 MCP Server 暴露 | [pulsemcp.com/servers/claude-code](https://www.pulsemcp.com/servers/claude-code) |
| **claude-bridge-mcp** | 桥接 Claude 与其他 MCP 客户端 | LobeHub MCP 市场 |
| **Remote MCP** | MCP 协议原生支持远程服务器 | [modelcontextprotocol.io](https://modelcontextprotocol.io/docs/develop/connect-remote-servers) |

**Claude Code 作为 MCP Server** 的能力：
- 暴露 file operations、git commands、web operations 等工具
- 其他 MCP 客户端可调用

### 13.6 飞书中间层可行性

**现有基础**：
- OpenClaw 已有飞书 WebSocket 长连接（被动接收消息）
- Claude Code 已有飞书 Webhook 通知（主动发消息）

**方案设计**：

```
Claude Code (Windows)                OpenClaw (Mac Mini)
      │                                     │
      │  Stop hook: 任务完成                 │
      ├──────→ 飞书消息（指定群/用户）────────→│
      │                                     │  监听到消息
      │                                     │  触发 agent 执行
      │                                     │
      │  ← 飞书消息（执行结果）←──────────────┤
      │                                     │
```

**实现路径**：

1. **Claude Code → OpenClaw**：
   - 使用 `Stop` hook 在任务完成时发飞书消息
   - 消息格式约定：`@Matrix 请执行: <指令>`
   - OpenClaw 监听到后触发对应 agent

2. **OpenClaw → Claude Code**：
   - 更困难，因为 Claude Code 无法被外部触发
   - 可行方案：OpenClaw 写入 `~/.claude/inbox/` 文件，Claude Code 启动时 `SessionStart` hook 读取

**优势**：
- 利用现有飞书集成，无需新建通道
- 消息有审计记录
- 可人工介入（在飞书群看到消息后手动处理）

**局限**：
- 非实时（Claude Code 需启动会话才能处理 inbox）
- 依赖飞书稳定性

### 13.7 推荐协作架构

基于调研，推荐三层递进方案：

**第一层：飞书消息中转（最快落地）**
```
Claude Code Stop hook → 飞书群消息 → OpenClaw 监听执行
延迟：秒级（OpenClaw 实时监听飞书）
实现难度：低（复用现有集成）
```

**第二层：共享文件 + 轮询（次选）**
```
Claude Code 写入 → GitHub/本地共享目录 → OpenClaw cron 轮询读取
延迟：分钟级
实现难度：低（已有 git 同步）
```

**第三层：MCP Server 双向桥接（远期）**
```
Claude Code as MCP Server ←→ 中间层 MCP Client ←→ OpenClaw API
延迟：秒级
实现难度：高（需开发 MCP 适配层）
```

### 13.8 下一步行动

| 优先级 | 任务 | 预计工作量 |
|--------|------|------------|
| P0 | 实现 Claude Code → 飞书 → OpenClaw 单向触发 | 2h |
| P1 | 约定消息格式和 agent 路由规则 | 1h |
| P2 | 测试 Claude Code MCP Server 能力 | 4h |
| P3 | 评估 A2A 协议在两者间的适用性 | 调研 |
