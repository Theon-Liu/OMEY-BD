#!/usr/bin/env python3
"""飞书远程审批服务 - 部署在阿里云 ECS

接收 Claude Code 权限请求，发送飞书交互卡片，处理按钮回调。

部署: ECS ~/approval-server/approval_server.py
端口: 9800
"""

import json
import os
import threading
import time
import uuid

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

# ============ 配置 ============
SHARED_SECRET = os.environ.get("APPROVAL_SECRET", "claude-approval-2026")
FEISHU_APP_ID = "cli_a92aad9e62789bd9"
FEISHU_APP_SECRET = "5cem3R8gBeAuXwcttaN5wfXgQJ0rL6Cz"
FEISHU_CHAT_ID = os.environ.get("FEISHU_CHAT_ID", "oc_a17cb71ced0248a86be04c8b1dbb0d3d")
REQUEST_TTL = 600  # 10 分钟过期

# ============ 内存存储 ============
pending_requests = {}  # {request_id: {status, tool_name, ..., user_choice}}
token_cache = {"token": "", "expires": 0}
lock = threading.Lock()

# 需要富交互的工具类型
RICH_INTERACTION_TOOLS = {"AskUserQuestion", "ExitPlanMode", "EnterPlanMode"}


def get_tenant_token():
    """获取飞书 tenant_access_token（带缓存）"""
    now = time.time()
    if token_cache["token"] and token_cache["expires"] > now:
        return token_cache["token"]
    resp = requests.post(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET},
        timeout=10,
    )
    data = resp.json()
    token_cache["token"] = data.get("tenant_access_token", "")
    token_cache["expires"] = now + data.get("expire", 7200) - 60
    return token_cache["token"]


def verify_auth(req):
    """验证共享密钥"""
    auth = req.headers.get("Authorization", "")
    return auth == f"Bearer {SHARED_SECRET}"


def build_ask_user_card(req_id, tool_input, project):
    """构建 AskUserQuestion 的富交互卡片"""
    questions = tool_input.get("questions", [])
    elements = [
        {
            "tag": "markdown",
            "content": f"**项目**: {project}\n**Claude 需要你做选择**",
        }
    ]

    for i, q in enumerate(questions):
        question_text = q.get("question", "未知问题")
        options = q.get("options", [])

        # 构建选项说明文本
        options_desc = []
        for j, opt in enumerate(options):
            label = opt.get("label", f"选项{j+1}")
            desc = opt.get("description", "")
            if desc:
                options_desc.append(f"**{j+1}. {label}**: {desc}")
            else:
                options_desc.append(f"**{j+1}. {label}**")

        elements.append({
            "tag": "markdown",
            "content": f"\n**问题 {i+1}**: {question_text}\n\n" + "\n".join(options_desc),
        })

        # 按钮只显示序号+短label
        option_actions = []
        for j, opt in enumerate(options):
            label = opt.get("label", f"选项{j+1}")
            # 按钮显示序号，方便对应上面的说明
            btn_text = f"{j+1}. {label[:12]}" if len(label) > 12 else f"{j+1}. {label}"
            option_actions.append({
                "tag": "button",
                "text": {"tag": "plain_text", "content": btn_text},
                "type": "primary" if j == 0 else "default",
                "value": {
                    "action": "select_option",
                    "id": req_id,
                    "question_idx": i,
                    "option_idx": j,
                    "option_label": label,
                },
            })

        if option_actions:
            elements.append({"tag": "action", "actions": option_actions})

    # 添加取消按钮
    elements.append({
        "tag": "action",
        "actions": [{
            "tag": "button",
            "text": {"tag": "plain_text", "content": "取消/跳过"},
            "type": "danger",
            "value": {"action": "deny", "id": req_id},
        }]
    })

    return {
        "header": {
            "title": {"tag": "plain_text", "content": "Claude Code 问题"},
            "template": "blue",
        },
        "elements": elements,
    }


def build_exit_plan_card(req_id, tool_input, project):
    """构建 ExitPlanMode 的确认卡片"""
    plan_text = ""
    if isinstance(tool_input, dict):
        # 尝试提取计划内容
        plan_text = tool_input.get("plan", tool_input.get("summary", ""))
        if isinstance(plan_text, list):
            plan_text = "\n".join([f"• {item}" for item in plan_text[:10]])

    if not plan_text:
        plan_text = str(tool_input)[:500]

    return {
        "header": {
            "title": {"tag": "plain_text", "content": "Claude Code 计划确认"},
            "template": "green",
        },
        "elements": [
            {
                "tag": "markdown",
                "content": f"**项目**: {project}\n\n**计划内容**:\n{plan_text[:800]}",
            },
            {
                "tag": "action",
                "actions": [
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": "执行计划"},
                        "type": "primary",
                        "value": {"action": "approve", "id": req_id},
                    },
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": "取消"},
                        "type": "danger",
                        "value": {"action": "deny", "id": req_id},
                    },
                ],
            },
        ],
    }


def build_default_card(req_id, tool_name, tool_input, project, has_suggestions=False):
    """构建默认的权限请求卡片"""
    if isinstance(tool_input, dict):
        cmd = tool_input.get("command", tool_input.get("file_path", ""))
    else:
        cmd = str(tool_input)
    cmd_display = cmd[:200] if cmd else str(tool_input)[:200]

    actions = [
        {
            "tag": "button",
            "text": {"tag": "plain_text", "content": "批准"},
            "type": "primary",
            "value": {"action": "approve", "id": req_id},
        },
    ]

    if has_suggestions:
        actions.append({
            "tag": "button",
            "text": {"tag": "plain_text", "content": "永久允许"},
            "type": "default",
            "value": {"action": "always_allow", "id": req_id},
        })

    actions.append({
        "tag": "button",
        "text": {"tag": "plain_text", "content": "拒绝"},
        "type": "danger",
        "value": {"action": "deny", "id": req_id},
    })

    return {
        "header": {
            "title": {"tag": "plain_text", "content": "Claude Code 权限请求"},
            "template": "orange",
        },
        "elements": [
            {
                "tag": "markdown",
                "content": (
                    f"**项目**: {project}\n"
                    f"**工具**: {tool_name}\n"
                    f"**内容**: `{cmd_display}`"
                ),
            },
            {"tag": "action", "actions": actions},
        ],
    }


def send_feishu_card(req_id, tool_name, tool_input, project, has_suggestions=False):
    """发送飞书交互卡片，根据工具类型选择不同卡片模板"""
    token = get_tenant_token()
    if not token or not FEISHU_CHAT_ID:
        return False

    # 根据工具类型选择卡片模板
    if tool_name == "AskUserQuestion":
        card = build_ask_user_card(req_id, tool_input, project)
    elif tool_name in ("ExitPlanMode", "EnterPlanMode"):
        card = build_exit_plan_card(req_id, tool_input, project)
    else:
        card = build_default_card(req_id, tool_name, tool_input, project, has_suggestions)

    resp = requests.post(
        "https://open.feishu.cn/open-apis/im/v1/messages",
        params={"receive_id_type": "chat_id"},
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={
            "receive_id": FEISHU_CHAT_ID,
            "msg_type": "interactive",
            "content": json.dumps(card, ensure_ascii=False),
        },
        timeout=10,
    )
    return resp.status_code == 200


def cleanup_expired():
    """清理过期请求"""
    now = time.time()
    with lock:
        expired = [
            k for k, v in pending_requests.items()
            if now - v["created_at"] > REQUEST_TTL
        ]
        for k in expired:
            del pending_requests[k]


# ============ API 路由 ============


@app.route("/api/request", methods=["POST"])
def create_request():
    """接收审批请求，发飞书卡片"""
    if not verify_auth(request):
        return jsonify({"error": "unauthorized"}), 401

    data = request.json or {}
    req_id = str(uuid.uuid4())[:8]
    tool_name = data.get("tool_name", "unknown")
    tool_input = data.get("tool_input", {})
    project = data.get("project", "unknown")
    suggestions = data.get("suggestions", [])

    with lock:
        pending_requests[req_id] = {
            "status": "pending",
            "tool_name": tool_name,
            "tool_input": tool_input,
            "project": project,
            "created_at": time.time(),
        }

    send_feishu_card(req_id, tool_name, tool_input, project, has_suggestions=bool(suggestions))
    cleanup_expired()

    return jsonify({"id": req_id, "status": "pending"})


@app.route("/api/result/<req_id>", methods=["GET"])
def get_result(req_id):
    """轮询审批结果"""
    if not verify_auth(request):
        return jsonify({"error": "unauthorized"}), 401

    with lock:
        entry = pending_requests.get(req_id)

    if not entry:
        return jsonify({"error": "not_found"}), 404

    if time.time() - entry["created_at"] > REQUEST_TTL:
        return jsonify({"status": "expired"}), 410

    result = {"status": entry["status"]}
    if entry.get("user_choice"):
        result["user_choice"] = entry["user_choice"]
    return jsonify(result)


@app.route("/api/feishu/callback", methods=["POST"])
def feishu_callback():
    """飞书卡片按钮回调"""
    data = request.json or {}
    print(f"[Callback] Received: {json.dumps(data, ensure_ascii=False)[:500]}")

    # 飞书卡片回调验证（challenge）
    if "challenge" in data:
        return jsonify({"challenge": data["challenge"]})

    # 解析按钮动作 - 支持两种格式
    # 格式1（事件订阅）: {"event": {"action": {...}}}
    # 格式2（旧版/直接）: {"action": {...}}
    if "event" in data:
        action = data["event"].get("action", {})
    else:
        action = data.get("action", {})

    value = action.get("value", {})
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except (json.JSONDecodeError, TypeError):
            value = {}

    req_id = value.get("id", "")
    action_type = value.get("action", "")
    print(f"[Callback] Parsed: req_id={req_id}, action={action_type}")

    valid_actions = ("approve", "deny", "always_allow", "select_option")
    if not req_id or action_type not in valid_actions:
        print(f"[Callback] Ignored: invalid req_id or action")
        return jsonify({"msg": "ignored"})

    with lock:
        entry = pending_requests.get(req_id)
        if entry and entry["status"] == "pending":
            if action_type == "select_option":
                # 用户在 AskUserQuestion 中选择了选项
                option_label = value.get("option_label", "")
                question_idx = value.get("question_idx", 0)
                option_idx = value.get("option_idx", 0)
                entry["status"] = "selected"
                entry["user_choice"] = {
                    "question_idx": question_idx,
                    "option_idx": option_idx,
                    "option_label": option_label,
                }
                print(f"[Callback] Updated {req_id} to selected: {option_label}")
            else:
                status_map = {
                    "approve": "approved",
                    "always_allow": "always_allow",
                    "deny": "denied",
                }
                entry["status"] = status_map[action_type]
                print(f"[Callback] Updated {req_id} to {entry['status']}")
        else:
            print(f"[Callback] Entry not found or already processed: {req_id}")

    return jsonify({"msg": "ok"})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "pending": len(pending_requests)})


if __name__ == "__main__":
    print(f"Approval server starting on :9800")
    print(f"FEISHU_CHAT_ID: {FEISHU_CHAT_ID or '(not set)'}")
    app.run(host="0.0.0.0", port=9800)
