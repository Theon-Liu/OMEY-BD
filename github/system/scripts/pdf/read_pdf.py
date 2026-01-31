#!/usr/bin/env python3
"""读取 PDF 文件内容"""
import sys
from pypdf import PdfReader

def read_pdf(file_path, pages=None):
    """
    读取 PDF 文件

    Args:
        file_path: PDF 文件路径
        pages: 页码范围，如 "1-5" 或 "1,3,5"
    """
    try:
        reader = PdfReader(file_path)
        total_pages = len(reader.pages)
        print(f"## 文件: {file_path}")
        print(f"## 总页数: {total_pages}\n")

        if pages:
            if '-' in pages:
                start, end = map(int, pages.split('-'))
                page_list = range(start - 1, min(end, total_pages))
            else:
                page_list = [int(p) - 1 for p in pages.split(',')]
        else:
            page_list = range(total_pages)

        for i in page_list:
            if 0 <= i < total_pages:
                text = reader.pages[i].extract_text()
                print(f"### 第 {i + 1} 页")
                print(text)
                print()
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python read_pdf.py <file.pdf> [pages]")
        print("  pages: 1-5 或 1,3,5")
        sys.exit(1)

    file_path = sys.argv[1]
    pages = sys.argv[2] if len(sys.argv) > 2 else None
    read_pdf(file_path, pages)
