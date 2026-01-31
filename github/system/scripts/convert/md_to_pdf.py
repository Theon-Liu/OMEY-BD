#!/usr/bin/env python3
"""Markdown 转 PDF - 使用 Playwright 渲染（轻量方案）"""
import sys
import os
import asyncio
import markdown

async def md_to_pdf_async(input_path, output_path=None):
    """异步转换 Markdown 到 PDF"""
    from playwright.async_api import async_playwright

    if not output_path:
        output_path = os.path.splitext(input_path)[0] + '.pdf'

    with open(input_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    html_content = markdown.markdown(
        md_content,
        extensions=['tables', 'fenced_code', 'toc']
    )

    full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{
            font-family: "Microsoft YaHei", "SimSun", Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 20px;
            color: #333;
        }}
        h1, h2, h3 {{ color: #2c3e50; margin-top: 24px; }}
        h1 {{ font-size: 2em; border-bottom: 2px solid #eee; padding-bottom: 10px; }}
        h2 {{ font-size: 1.5em; border-bottom: 1px solid #eee; padding-bottom: 8px; }}
        code {{
            background-color: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: Consolas, Monaco, monospace;
        }}
        pre {{ background-color: #f5f5f5; padding: 16px; border-radius: 6px; overflow-x: auto; }}
        pre code {{ background-color: transparent; padding: 0; }}
        table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
        th {{ background-color: #f5f5f5; font-weight: 600; }}
        blockquote {{ border-left: 4px solid #ddd; padding-left: 16px; color: #666; margin: 16px 0; }}
        img {{ max-width: 100%; }}
    </style>
</head>
<body>{html_content}</body>
</html>"""

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_content(full_html, wait_until='networkidle')
        await page.pdf(path=output_path, format='A4', margin={'top': '20mm', 'bottom': '20mm', 'left': '15mm', 'right': '15mm'})
        await browser.close()

    size = os.path.getsize(output_path)
    size_str = f"{size/1024:.1f} KB" if size < 1024*1024 else f"{size/1024/1024:.1f} MB"
    print(f"转换完成: {output_path} ({size_str})")

def md_to_pdf(input_path, output_path=None):
    """Markdown 转 PDF"""
    asyncio.run(md_to_pdf_async(input_path, output_path))

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python md_to_pdf.py <input.md> [output.pdf]")
        sys.exit(1)

    input_path = sys.argv[1]
    if not os.path.exists(input_path):
        print(f"错误: 文件不存在 - {input_path}", file=sys.stderr)
        sys.exit(1)

    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    md_to_pdf(input_path, output_path)
