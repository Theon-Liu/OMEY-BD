#!/usr/bin/env python3
"""PreToolUse 安全评估 hook

用 LLM 评估 Bash 命令是否安全，替代 type:prompt hook。
直接调用用户配置的 API，模型可控。
"""

import json
import os
import sys

import requests

# 清除代理，直连 API
for _var in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
    os.environ.pop(_var, None)

API_BASE = "https://dd.lvis.lol"
API_KEY = "sk-Pw7UlptMR6rUkSL1QcggG3jOczVTEG2h0GWqYXt2B0zOxA7y"
MODEL = "claude-haiku-4-5-20251001"

SYSTEM_PROMPT = """你是一个命令安全评估器。评估 Bash 命令是否安全。

安全命令（allow）：文件读取、代码执行、包管理、git 操作、网络诊断、docker 管理、系统信息查询。
危险命令（deny）：递归删除(rm -rf)、磁盘格式化、注册表编辑、系统文件修改、终止关键进程。

只返回 JSON，不要其他内容。"""


def main():
    try:
        data = json.loads(sys.stdin.read())
    except Exception:
        sys.exit(1)

    tool_name = data.get("tool_name", "")
    if tool_name != "Bash":
        sys.exit(0)

    command = data.get("tool_input", {}).get("command", "")
    if not command:
        sys.exit(0)

    try:
        resp = requests.post(
            f"{API_BASE}/v1/messages",
            headers={
                "x-api-key": API_KEY,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": MODEL,
                "max_tokens": 100,
                "system": SYSTEM_PROMPT,
                "messages": [
                    {
                        "role": "user",
                        "content": f"命令: {command}",
                    }
                ],
            },
            proxies={"http": "http://127.0.0.1:10808", "https": "http://127.0.0.1:10808"},
            timeout=10,
        )
        resp.raise_for_status()
        text = resp.json()["content"][0]["text"]

        # 解析 LLM 返回的 JSON
        result = json.loads(text)
        decision = result.get("decision", "allow")

        if decision == "deny":
            reason = result.get("reason", "命令被判定为不安全")
            print(json.dumps({"decision": "block", "reason": reason}))
        # allow → 不输出，静默通过

    except Exception:
        # API 失败 → 静默通过，不阻塞用户
        pass


if __name__ == "__main__":
    main()
