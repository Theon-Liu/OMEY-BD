#!/usr/bin/env python3
"""读取 Word 文档"""
import sys
from docx import Document

def read_docx(file_path):
    """读取 Word 文档内容"""
    try:
        doc = Document(file_path)
        print(f"## 文件: {file_path}\n")

        for i, para in enumerate(doc.paragraphs, 1):
            if para.text.strip():
                style = para.style.name if para.style else "Normal"
                if 'Heading' in style:
                    level = style.replace('Heading ', '')
                    print(f"{'#' * int(level)} {para.text}")
                else:
                    print(para.text)
                print()

        # 读取表格
        for i, table in enumerate(doc.tables, 1):
            print(f"\n### 表格 {i}")
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                print("| " + " | ".join(cells) + " |")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python read_docx.py <file.docx>")
        sys.exit(1)

    read_docx(sys.argv[1])
