#!/usr/bin/env python3
"""Claude Code 远程审批 hook

PermissionRequest 事件触发时：
1. 读取 stdin JSON（工具名、参数等）
2. POST 到 ECS 审批服务
3. 轮询结果（每 3 秒）
4. 输出 allow/deny JSON

降级：ECS 不可达或超时 → exit(1) → 回退到 CLI 手动确认
"""

import io
import json
import os
import sys
import time

import requests

# Windows 强制 UTF-8 stdin
if sys.platform == "win32":
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")

# 清除代理环境变量，确保直连 ECS
for _var in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
    os.environ.pop(_var, None)

ECS_BASE = os.environ.get(
    "APPROVAL_SERVER", "http://106.14.38.162:9800"
)
SHARED_SECRET = os.environ.get(
    "APPROVAL_SECRET", "claude-approval-2026"
)
POLL_INTERVAL = 3  # 秒
POLL_TIMEOUT = 300  # 5 分钟


def main():
    log_file = os.path.expanduser("~/.claude/hooks/permission_hook.log")

    def log(msg):
        with open(log_file, "a") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")

    try:
        raw = sys.stdin.read()
        data = json.loads(raw)
        log(f"invoked: {raw[:200]}")
        log(f"keys: {list(data.keys())}")
        log(f"hook_event_name: {data.get('hook_event_name')}")
        log(f"permission_suggestions: {json.dumps(data.get('permission_suggestions', []), ensure_ascii=False)}")
    except Exception as e:
        log(f"parse error: {e}")
        sys.exit(1)

    if data.get("hook_event_name") != "PermissionRequest":
        sys.exit(1)

    tool_name = data.get("tool_name", "unknown")
    tool_input = data.get("tool_input", {})
    suggestions = data.get("permission_suggestions", [])
    cwd = data.get("cwd", "")
    project = os.path.basename(cwd) if cwd else "unknown"

    headers = {
        "Authorization": f"Bearer {SHARED_SECRET}",
        "Content-Type": "application/json",
    }

    # 禁用代理，直连 ECS
    no_proxy = {"http": None, "https": None}

    # 1. 发送审批请求
    try:
        log(f"sending request to {ECS_BASE}")
        resp = requests.post(
            f"{ECS_BASE}/api/request",
            json={
                "tool_name": tool_name,
                "tool_input": tool_input,
                "project": project,
                "suggestions": suggestions,
            },
            headers=headers,
            proxies=no_proxy,
            timeout=10,
        )
        resp.raise_for_status()
        req_id = resp.json().get("id")
        log(f"request sent, id={req_id}")
        if not req_id:
            log("no req_id")
            sys.exit(1)
    except Exception as e:
        log(f"request error: {e}")
        sys.exit(1)

    # 2. 轮询结果
    start = time.time()
    while time.time() - start < POLL_TIMEOUT:
        time.sleep(POLL_INTERVAL)
        try:
            resp = requests.get(
                f"{ECS_BASE}/api/result/{req_id}",
                headers=headers,
                proxies=no_proxy,
                timeout=10,
            )
            resp_data = resp.json()
            status = resp_data.get("status")
            user_choice = resp_data.get("user_choice")
        except Exception:
            continue

        if status == "approved":
            result = {
                "hookSpecificOutput": {
                    "hookEventName": "PermissionRequest",
                    "decision": {"behavior": "allow"},
                }
            }
            log("approved → sending allow")
            print(json.dumps(result))
            return
        elif status == "always_allow":
            # 永久允许：返回 updatedPermissions 加入白名单
            decision = {"behavior": "allow"}
            if suggestions:
                decision["updatedPermissions"] = suggestions
            result = {
                "hookSpecificOutput": {
                    "hookEventName": "PermissionRequest",
                    "decision": decision,
                }
            }
            log(f"always_allow → sending allow + {len(suggestions)} rules")
            print(json.dumps(result))
            return
        elif status == "selected":
            # 用户在飞书选择了选项（AskUserQuestion）
            # 通过 deny + message 把选择传回给 Claude
            if user_choice:
                choice_label = user_choice.get("option_label", "")
                choice_msg = f"用户通过飞书远程选择了: {choice_label}"
            else:
                choice_msg = "用户已通过飞书做出选择"
            result = {
                "hookSpecificOutput": {
                    "hookEventName": "PermissionRequest",
                    "decision": {
                        "behavior": "deny",
                        "message": choice_msg,
                    },
                }
            }
            log(f"selected → sending deny with choice: {choice_msg}")
            print(json.dumps(result))
            return
        elif status == "denied":
            result = {
                "hookSpecificOutput": {
                    "hookEventName": "PermissionRequest",
                    "decision": {
                        "behavior": "deny",
                        "message": "远程审批被拒绝",
                    },
                }
            }
            log("denied → sending deny")
            print(json.dumps(result))
            return
        elif status == "expired":
            sys.exit(1)
        # status == "pending" → 继续轮询

    # 超时 → 回退到手动确认
    sys.exit(1)


if __name__ == "__main__":
    main()
