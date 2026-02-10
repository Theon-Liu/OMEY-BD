#!/usr/bin/env python3
"""SessionStart hook: 记录会话开始时间"""

import json
import sys
import os
import time

def main():
    try:
        data = json.loads(sys.stdin.read())
    except Exception:
        data = {}

    session_id = data.get("session_id", "unknown")
    ts_file = os.path.join(os.environ.get("TEMP", "/tmp"), f"claude_session_{session_id}.ts")

    with open(ts_file, "w") as f:
        f.write(str(time.time()))

if __name__ == "__main__":
    main()
