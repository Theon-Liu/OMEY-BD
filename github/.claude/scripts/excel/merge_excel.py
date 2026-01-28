#!/usr/bin/env python3
"""合并多个 Excel 文件"""
import sys
import pandas as pd
from pathlib import Path

def merge_excel(output_path, *input_files):
    """
    合并多个 Excel 文件

    Args:
        output_path: 输出文件路径
        input_files: 输入文件列表
    """
    try:
        all_dfs = []
        for file in input_files:
            df = pd.read_excel(file)
            df['_source_file'] = Path(file).name
            all_dfs.append(df)
            print(f"读取: {file} ({len(df)} 行)")

        merged = pd.concat(all_dfs, ignore_index=True)
        merged.to_excel(output_path, index=False)
        print(f"\n合并完成: {output_path}")
        print(f"总行数: {len(merged)}")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python merge_excel.py <output.xlsx> <file1.xlsx> <file2.xlsx> ...")
        sys.exit(1)

    output_path = sys.argv[1]
    input_files = sys.argv[2:]
    merge_excel(output_path, *input_files)
