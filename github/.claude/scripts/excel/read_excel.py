#!/usr/bin/env python3
"""读取 Excel 文件内容"""
import sys
import pandas as pd

def read_excel(file_path, sheet_name=None):
    """
    读取 Excel 文件

    Args:
        file_path: Excel 文件路径
        sheet_name: 工作表名称，默认读取所有
    """
    try:
        if sheet_name:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            print(f"## Sheet: {sheet_name}")
            print(df.to_markdown(index=False))
        else:
            xlsx = pd.ExcelFile(file_path)
            print(f"## 文件: {file_path}")
            print(f"## 工作表: {xlsx.sheet_names}\n")
            for sheet in xlsx.sheet_names:
                df = pd.read_excel(xlsx, sheet_name=sheet)
                print(f"### {sheet}")
                print(df.to_markdown(index=False))
                print()
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python read_excel.py <file.xlsx> [sheet_name]")
        sys.exit(1)

    file_path = sys.argv[1]
    sheet_name = sys.argv[2] if len(sys.argv) > 2 else None
    read_excel(file_path, sheet_name)
