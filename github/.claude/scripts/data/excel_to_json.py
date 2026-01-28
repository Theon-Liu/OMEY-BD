#!/usr/bin/env python3
"""Excel 转 JSON"""
import sys
import pandas as pd

def excel_to_json(input_path, output_path=None, sheet_name=None):
    """Excel 转 JSON"""
    try:
        if not output_path:
            output_path = input_path.rsplit('.', 1)[0] + '.json'

        df = pd.read_excel(input_path, sheet_name=sheet_name or 0)
        df.to_json(output_path, orient='records', force_ascii=False, indent=2)
        print(f"转换完成: {output_path}")
        print(f"记录数: {len(df)}")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python excel_to_json.py <input.xlsx> [output.json] [sheet_name]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    sheet_name = sys.argv[3] if len(sys.argv) > 3 else None
    excel_to_json(input_path, output_path, sheet_name)
