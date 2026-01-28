#!/usr/bin/env python3
"""Markdown 转 HTML"""
import sys
import os
import markdown2

def md_to_html(input_path, output_path=None):
    """Markdown 转 HTML"""
    try:
        if not output_path:
            output_path = os.path.splitext(input_path)[0] + '.html'

        with open(input_path, 'r', encoding='utf-8') as f:
            md_content = f.read()

        html_body = markdown2.markdown(
            md_content,
            extras=['tables', 'fenced-code-blocks', 'header-ids', 'task_list']
        )

        full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{os.path.splitext(os.path.basename(input_path))[0]}</title>
    <style>
        body {{
            font-family: "Microsoft YaHei", "SimSun", sans-serif;
            line-height: 1.6;
            max-width: 900px;
            margin: 40px auto;
            padding: 0 20px;
            color: #333;
        }}
        h1, h2, h3 {{ color: #2c3e50; margin-top: 24px; }}
        h1 {{ font-size: 2em; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        h2 {{ font-size: 1.5em; border-bottom: 1px solid #bdc3c7; padding-bottom: 8px; }}
        code {{
            background-color: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: Consolas, Monaco, monospace;
        }}
        pre {{ background-color: #f8f8f8; padding: 16px; border-radius: 6px; }}
        pre code {{ background-color: transparent; padding: 0; }}
        table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 10px 12px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
        tr:nth-child(even) {{ background-color: #f9f9f9; }}
        ul, ol {{ padding-left: 30px; }}
        blockquote {{ border-left: 4px solid #3498db; padding-left: 16px; color: #666; }}
        a {{ color: #3498db; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>{html_body}</body>
</html>"""

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_html)

        size = os.path.getsize(output_path)
        print(f"转换完成: {output_path} ({size/1024:.1f} KB)")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python md_to_html.py <input.md> [output.html]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    md_to_html(input_path, output_path)
