#!/usr/bin/env python3
"""搜索降级 hook

PostToolUseFailure 触发时，检测是否为搜索工具失败。
如果是，通过 stdout 输出搜索策略提醒模型切换备选工具。

输出到 stdout 的内容会作为 user_feedback 注入模型上下文。
"""

import json
import sys
import os

RULES_DIR = os.path.expanduser("~/.claude/rules")

# 失败计数文件
COUNTER_FILE = os.path.join(
    os.environ.get("TEMP", "/tmp"),
    "claude_search_fail_count.json",
)


def load_counter() -> dict:
    try:
        with open(COUNTER_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def save_counter(counter: dict):
    try:
        with open(COUNTER_FILE, "w") as f:
            json.dump(counter, f)
    except Exception:
        pass


def read_rules_file(filename: str) -> str:
    path = os.path.join(RULES_DIR, filename)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def main():
    try:
        data = json.loads(sys.stdin.read())
    except Exception:
        return

    tool_name = data.get("tool_name", "")

    # 只处理 WebSearch 失败
    if tool_name != "WebSearch":
        return

    # 累计失败次数
    counter = load_counter()
    count = counter.get("WebSearch", 0) + 1
    counter["WebSearch"] = count
    save_counter(counter)

    # 第 1-2 次失败：简短提醒
    if count < 3:
        msg = (
            f"[搜索降级提醒] WebSearch 已连续失败 {count} 次。"
            f"再失败 {3 - count} 次将触发切换。"
            "考虑：中文内容用 SerpAPI，英文用 Brave Search。"
        )
        print(msg)
        return

    # 第 3 次及以上：注入完整搜索策略
    api_search = read_rules_file("api-search.md")

    msg = (
        f"[搜索降级触发] WebSearch 已连续失败 {count} 次，"
        "必须立即切换备选搜索工具！\n\n"
        "## 可用搜索 API\n\n"
        f"{api_search}\n"
        "## 切换规则\n"
        "- 中文内容 → SerpAPI（不走代理）\n"
        "- 英文内容 → Brave Search\n"
        "- 以上都失败 → Tavily\n"
        "- 禁止继续使用 WebSearch"
    )
    print(msg)


if __name__ == "__main__":
    main()
