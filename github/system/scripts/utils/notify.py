#!/usr/bin/env python3
"""Server酱微信推送脚本

用法:
    python notify.py "标题" ["详细内容(支持Markdown)"]

配置:
    环境变量 SERVERCHAN_KEY 或全局 CLAUDE.md 中的 SendKey
"""

import sys
import os
import json
import urllib.request
import urllib.parse
import urllib.error

# SendKey 优先从环境变量读取，否则使用硬编码默认值
SENDKEY = os.environ.get("SERVERCHAN_KEY", "SCT313594TWQMn2HIFhPLpTm4YYwwKLWUP")
API_URL = f"https://sctapi.ftqq.com/{SENDKEY}.send"

# 代理配置（从环境变量读取）
PROXY = os.environ.get("HTTPS_PROXY", os.environ.get("https_proxy", ""))


def send(title: str, desp: str = "") -> dict:
    """发送消息到微信

    Args:
        title: 消息标题（必填，最长 32 字符）
        desp: 消息内容（选填，支持 Markdown）

    Returns:
        API 响应 dict
    """
    data = urllib.parse.urlencode({
        "title": title[:32],
        "desp": desp,
    }).encode("utf-8")

    req = urllib.request.Request(API_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")

    # 配置代理
    if PROXY:
        proxy_handler = urllib.request.ProxyHandler({"https": PROXY})
        opener = urllib.request.build_opener(proxy_handler)
    else:
        opener = urllib.request.build_opener()

    try:
        with opener.open(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result
    except urllib.error.HTTPError as e:
        return {"code": e.code, "message": f"HTTP {e.code}: {e.reason}"}
    except Exception as e:
        return {"code": -1, "message": str(e)}


def main():
    if len(sys.argv) < 2:
        print("用法: python notify.py <标题> [详细内容]")
        sys.exit(1)

    title = sys.argv[1]
    desp = sys.argv[2] if len(sys.argv) > 2 else ""

    result = send(title, desp)

    if result.get("code") == 0:
        print(f"[推送成功] {title}")
    else:
        code = result.get("code", "unknown")
        msg = result.get("message", "未知错误")
        print(f"[推送失败] code={code}, message={msg}")
        sys.exit(1)


if __name__ == "__main__":
    main()
