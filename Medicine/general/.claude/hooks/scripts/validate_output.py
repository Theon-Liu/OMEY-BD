#!/usr/bin/env python3
"""
PostToolUse Hook: 验证输出文件
在 Write 工具执行后验证输出文件的格式和内容
"""

import json
import sys
import os
from pathlib import Path

def validate_output(file_path: str, content: str) -> list:
    """验证输出文件"""
    issues = []

    # 检查是否在 outputs 目录
    if 'outputs' in file_path:
        # 检查必要的元数据
        if file_path.endswith('.md'):
            if '数据来源' not in content and 'source' not in content.lower():
                issues.append("缺少数据来源标注")
            if '时间' not in content and 'date' not in content.lower():
                issues.append("缺少时间戳")

        # 检查 JSON 格式
        if file_path.endswith('.json'):
            try:
                data = json.loads(content)
                if 'metadata' not in data:
                    issues.append("JSON 缺少 metadata 字段")
            except json.JSONDecodeError:
                issues.append("JSON 格式无效")

    return issues

def main():
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)

    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    # 只处理 Write 工具
    if tool_name != 'Write':
        sys.exit(0)

    file_path = tool_input.get('file_path', '')
    content = tool_input.get('content', '')

    # 验证输出
    issues = validate_output(file_path, content)

    if issues:
        # 有问题，提供反馈给 Claude
        output = {
            "decision": "block",
            "reason": f"输出验证发现问题:\n" + "\n".join(f"- {i}" for i in issues),
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": "请修复上述问题后重新输出"
            }
        }
        print(json.dumps(output, ensure_ascii=False))

    sys.exit(0)

if __name__ == '__main__':
    main()
