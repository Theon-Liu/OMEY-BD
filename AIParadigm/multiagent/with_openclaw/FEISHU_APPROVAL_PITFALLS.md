# 飞书远程审批踩坑全记录

> 日期：2026-02-26
> 项目：Claude Code 飞书远程审批系统
> 耗时：约 20 轮对话排查

## 系统架构

```
Windows (Claude Code)                    阿里云 ECS (106.14.38.162:9800)
permission_hook.py                       approval_server.py (Flask)
  1. POST /api/request ──────────────→   接收 → 飞书 API 发交互卡片
  2. GET /api/result/:id 轮询 ←───────   存储 pending 状态
                                         POST /api/feishu/callback ← 飞书按钮回调
                                         更新状态 approved/denied
  3. 轮询拿到结果 → stdout JSON ──→ Claude Code 自动通过/拒绝
```

降级：ECS 不可达或超时 → hook exit(1) → 回退到 CLI 手动确认

## 坑 1：hook 输出格式（根因，最致命）

### 现象

飞书点"批准" → ECS 状态变 approved → hook 轮询拿到结果 → 输出 JSON → 但 Claude Code 弹窗不消失，用户仍需手动点 Yes。

### 原因

Claude Code `PermissionRequest` hook 的输出格式有**未文档化的严格要求**：

```json
// 错误格式（被 Claude Code 静默忽略，不报错不生效）
{"decision": "allow"}

// 正确格式（唯一有效的格式）
{
  "hookSpecificOutput": {
    "hookEventName": "PermissionRequest",
    "decision": {"behavior": "allow"}
  }
}
```

deny 同理：
```json
{
  "hookSpecificOutput": {
    "hookEventName": "PermissionRequest",
    "decision": {
      "behavior": "deny",
      "message": "远程审批被拒绝"
    }
  }
}
```

### 关键机制

- 权限弹窗与 hook 脚本是**并行执行**的
- hook 返回正确格式 → 弹窗自动消失（<50ms 则用户无感，1-2s 则短暂闪现）
- hook 返回错误格式 → 被静默忽略 → 弹窗留在原地
- hook exit(1) → 回退到手动确认（设计如此）

### 信息来源

GitHub issue: anthropics/claude-code#19298（v2.1.12 起生效）

### 教训

- Claude Code hook 文档不完整，实际行为以源码和 issue 为准
- 错误格式不报错不警告，极难排查
- 一定要在 hook 中加日志，记录实际输出的 JSON

## 坑 2：飞书回调数据嵌套

### 现象

飞书卡片按钮点击后，ECS 收到回调，但解析不到 action 数据。

### 原因

飞书有两种回调格式：

```python
# 事件订阅模式（card.action.trigger）- 数据嵌套在 event.action
data = {
  "event": {
    "action": {
      "value": {"action": "approve", "request_id": "xxx"}
    }
  }
}

# 直接回调模式 - 数据在顶层 action
data = {
  "action": {
    "value": {"action": "approve", "request_id": "xxx"}
  }
}
```

### 修复

```python
def handle_callback(data):
    # 兼容两种格式
    action = data.get("action") or data.get("event", {}).get("action")
    if not action:
        return {"error": "no action"}, 400
    value = action.get("value", {})
    # ...
```

### 教训

飞书开发者后台配置"卡片回调"和"事件订阅"是两个不同的入口，回调格式不同。

## 坑 3：代理环境变量污染

### 现象

hook 脚本 requests.post() 到 ECS 超时或连接失败。

### 原因

Claude Code 注入了 `HTTP_PROXY`/`HTTPS_PROXY` 环境变量（指向本地代理），hook 作为子进程继承了这些变量。requests 库自动使用代理，导致：

- 本地代理可能无法访问公网 ECS
- 或代理增加了额外延迟

### 修复

在 hook 脚本开头清除代理：

```python
import os
for var in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
    os.environ.pop(var, None)
```

并且 requests 调用时显式禁用代理：

```python
resp = requests.post(url, json=data, proxies={"http": None, "https": None})
```

### 教训

Claude Code 的环境变量会污染 hook 子进程，敏感操作（网络连接、文件路径）要显式覆盖。

## 坑 4：项目级 settings 覆盖全局

### 现象

同一个 hook，在 test 项目工作正常，在 with_openclaw 项目不生效。

### 原因

`with_openclaw/.claude/settings.local.json` 有自己的 `permissions` 块，但缺少 `defaultMode`。Claude Code 对项目级和全局配置是**合并**关系，但某些字段缺失会导致行为差异。

### 修复

项目级 settings.local.json 添加：
```json
{
  "permissions": {
    "defaultMode": "acceptEdits"
  }
}
```

### 教训

- 全局 `~/.claude/settings.json` 和项目级 `.claude/settings.local.json` 会合并
- 项目级缺失的字段不会自动继承全局值（部分字段）
- 排查权限问题时要检查两个文件

## 坑 5：Webhook 机器人 vs 应用机器人

### 现象

想用飞书 Webhook 机器人发带按钮的交互卡片，按钮点击无回调。

### 原因

飞书 **Webhook 机器人不支持按钮回调**，只能做 URL 跳转（打开链接）。要实现点击回调，必须：

1. 使用飞书**应用机器人**（需创建企业应用）
2. 配置卡片回调 URL（公网可访问的 HTTP 服务）
3. 将机器人拉入群聊

### 修复

使用已有的飞书应用 `cli_a903d3c1d0719bc2`，在开发者后台配置卡片回调地址。

### 教训

飞书 Webhook 只适合单向通知，交互场景必须用应用机器人。

## 坑 6：飞书卡片消息延迟

### 现象

hook 发送审批请求后，飞书迟迟收不到卡片（几十秒甚至更久）。

### 可能原因

1. ECS 服务启动慢或首次请求冷启动
2. 飞书 API 调用走了代理（应直连）
3. 飞书平台本身偶发延迟

### 排查方法

1. ECS 加日志：`print(f"[{time}] 发送卡片到 {chat_id}")`
2. 飞书 API 调用确保直连（ECS 在国内，不需要代理）
3. 用 `curl` 直接调飞书 API 测试响应时间

## 调试清单

排查远程审批问题时，按顺序检查：

| # | 检查点 | 命令/方法 |
|---|--------|----------|
| 1 | ECS 服务存活 | `curl http://106.14.38.162:9800/health` |
| 2 | hook 是否被触发 | 看 `~/.claude/hooks/permission_hook.log` |
| 3 | hook 能否连 ECS | 日志中 `request sent, id=xxx` |
| 4 | 飞书收到卡片 | 手机飞书群 |
| 5 | 回调到达 ECS | ECS 日志 `[Callback] Received` |
| 6 | 状态更新成功 | `curl .../api/result/{id}` 返回 approved |
| 7 | hook 输出格式 | 日志中 `approved → sending allow` |

如果 1-6 都正常，7 也打印了，但 Claude 弹窗不消失 → **就是输出格式问题**。

## 最终工作配置

### permission_hook.py 核心输出代码

```python
if status == "approved":
    result = {
        "hookSpecificOutput": {
            "hookEventName": "PermissionRequest",
            "decision": {"behavior": "allow"},
        }
    }
    print(json.dumps(result))
    return
```

### settings.json hook 配置

```json
{
  "hooks": {
    "PermissionRequest": [
      {
        "type": "command",
        "command": "python ~/.claude/hooks/permission_hook.py",
        "timeout": 600
      }
    ]
  }
}
```

### 飞书应用配置

- 应用 ID: `cli_a903d3c1d0719bc2`
- 回调地址: `http://106.14.38.162:9800/api/feishu/callback`
- 群 chat_id: `oc_a17cb71ced0248a86be04c8b1dbb0d3d`

## 总结

这个系统涉及 4 个组件（Claude Code → hook → ECS → 飞书），任一环节出问题都会导致失败。排查顺序：

1. **先确认数据流通** — 每个节点加日志
2. **再确认格式正确** — 飞书回调格式、hook 输出格式
3. **最后确认配置一致** — 全局/项目级 settings、环境变量

最坑的是 hook 输出格式——错了不报错，静默失效，文档也没写清楚。
