#!/usr/bin/env python3
"""合并多个 PDF 文件"""
import sys
from pypdf import PdfWriter

def merge_pdf(output_path, *input_files):
    """
    合并多个 PDF 文件

    Args:
        output_path: 输出文件路径
        input_files: 输入文件列表
    """
    try:
        writer = PdfWriter()
        for file in input_files:
            writer.append(file)
            print(f"添加: {file}")

        with open(output_path, 'wb') as f:
            writer.write(f)
        print(f"\n合并完成: {output_path}")
        print(f"总页数: {len(writer.pages)}")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python merge_pdf.py <output.pdf> <file1.pdf> <file2.pdf> ...")
        sys.exit(1)

    output_path = sys.argv[1]
    input_files = sys.argv[2:]
    merge_pdf(output_path, *input_files)
