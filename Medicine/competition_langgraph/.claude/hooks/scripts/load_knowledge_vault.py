#!/usr/bin/env python3
"""
SessionStart Hook: 加载知识库上下文
在会话开始时自动加载 knowledge_vault 中的关键规则和方法论
"""

import json
import sys
import os
from pathlib import Path

def load_knowledge_vault():
    """加载知识库核心内容"""
    project_dir = os.environ.get('CLAUDE_PROJECT_DIR', '.')
    vault_path = Path(project_dir) / 'knowledge_vault'

    context_parts = []

    # 1. 加载硬规则
    rules_path = vault_path / 'rules'
    if rules_path.exists():
        for rule_file in rules_path.glob('*.yaml'):
            context_parts.append(f"[规则] {rule_file.stem}")

    # 2. 加载方法论摘要
    playbooks_path = vault_path / 'playbooks'
    if playbooks_path.exists():
        for pb_file in playbooks_path.glob('*.md'):
            context_parts.append(f"[方法论] {pb_file.stem}")

    # 3. 加载术语表
    glossary_path = vault_path / 'glossary'
    if glossary_path.exists():
        context_parts.append("[术语表] 已加载")

    return context_parts

def main():
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        input_data = {}

    source = input_data.get('source', 'startup')

    # 加载知识库
    loaded_items = load_knowledge_vault()

    # 构建上下文信息
    context = f"""
## 知识库已加载

会话类型: {source}
加载项目:
{chr(10).join(f'- {item}' for item in loaded_items) if loaded_items else '- 知识库为空'}

提示: 使用 /pipeline-eval 启动管线评估工作流
"""

    # 输出 JSON 格式
    output = {
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context.strip()
        }
    }

    print(json.dumps(output, ensure_ascii=False))
    sys.exit(0)

if __name__ == '__main__':
    main()
