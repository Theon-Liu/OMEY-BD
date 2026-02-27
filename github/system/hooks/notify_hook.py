#!/usr/bin/env python3
"""Claude Code 通知 hook

通过飞书 Webhook 机器人推送通知：
- Stop: 任务完成，耗时超过 2 分钟才推送
- PostToolUseFailure: Bash 命令失败，包含关键错误时推送
"""

import json
import sys
import os
import time
import requests

FEISHU_WEBHOOK = "https://open.feishu.cn/open-apis/bot/v2/hook/53a28478-5579-40fd-ad39-63a2c3a4bb00"
THRESHOLD_SECONDS = 120  # 2 分钟阈值


def send(title: str, content: str):
    """通过飞书 Webhook 发送通知"""
    try:
        requests.post(FEISHU_WEBHOOK, json={
            "msg_type": "interactive",
            "card": {
                "header": {
                    "title": {"tag": "plain_text", "content": title},
                    "template": "blue",
                },
                "elements": [
                    {"tag": "markdown", "content": content},
                ],
            },
        }, timeout=10)
    except Exception:
        pass


def get_session_start_time(session_id: str) -> float:
    """读取会话开始时间"""
    ts_file = os.path.join(
        os.environ.get("TEMP", "/tmp"),
        f"claude_session_{session_id}.ts",
    )
    try:
        with open(ts_file, "r") as f:
            return float(f.read().strip())
    except Exception:
        return 0.0


def format_duration(seconds: float) -> str:
    """格式化耗时"""
    m, s = divmod(int(seconds), 60)
    if m > 0:
        return f"{m}分{s}秒"
    return f"{s}秒"


def is_api_error(error_text: str) -> bool:
    """检测是否为付费 API 余额/认证错误"""
    keywords = ["401", "403", "429", "quota", "rate limit",
                "insufficient", "balance", "expired"]
    lower = error_text.lower()
    return any(k in lower for k in keywords)


def handle_stop(data: dict):
    """Stop 事件：任务完成，超过阈值才推送"""
    session_id = data.get("session_id", "unknown")
    start_time = get_session_start_time(session_id)
    if start_time == 0.0:
        return

    elapsed = time.time() - start_time
    if elapsed < THRESHOLD_SECONDS:
        return

    duration = format_duration(elapsed)
    cwd = data.get("cwd", "")
    project = os.path.basename(cwd) if cwd else "未知项目"
    send("Claude 任务完成", f"**项目**: {project}\n**耗时**: {duration}")


def handle_failure(data: dict):
    """PostToolUseFailure 事件：命令失败时推送"""
    tool_input = data.get("tool_input", {})
    tool_result = data.get("tool_result", {})

    command = ""
    if isinstance(tool_input, dict):
        command = tool_input.get("command", "")

    error = ""
    if isinstance(tool_result, dict):
        error = tool_result.get("stderr", "") or tool_result.get("error", "")
    elif isinstance(tool_result, str):
        error = tool_result

    # 只在检测到 API 错误时推送，普通命令失败不推送
    if is_api_error(error):
        send("API 错误告警", f"**命令**: `{command[:80]}`\n**错误**: {error[:200]}")


def handle_notification(data: dict):
    """Notification 事件：等待用户输入时推送"""
    ntype = data.get("notification_type", "")
    if ntype not in ("permission_prompt", "idle_prompt"):
        return
    message = data.get("message", "需要你的操作")
    cwd = data.get("cwd", "")
    project = os.path.basename(cwd) if cwd else "未知项目"
    title = "Claude 等待确认" if ntype == "permission_prompt" else "Claude 等待输入"
    send(title, f"**项目**: {project}\n{message[:300]}")


def main():
    try:
        data = json.loads(sys.stdin.read())
    except Exception:
        return

    event = data.get("hook_event_name", "")

    if event == "Stop":
        handle_stop(data)
    elif event == "PostToolUseFailure":
        handle_failure(data)
    elif event == "Notification":
        handle_notification(data)


if __name__ == "__main__":
    main()
