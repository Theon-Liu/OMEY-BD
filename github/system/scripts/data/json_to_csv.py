#!/usr/bin/env python3
"""JSON 转 CSV"""
import sys
import json
import pandas as pd

def json_to_csv(input_path, output_path=None):
    """
    JSON 转 CSV

    Args:
        input_path: JSON 文件路径
        output_path: CSV 输出路径，默认同名 .csv
    """
    try:
        if not output_path:
            output_path = input_path.rsplit('.', 1)[0] + '.csv'

        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            raise ValueError("JSON 格式不支持")

        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        print(f"转换完成: {output_path}")
        print(f"行数: {len(df)}, 列数: {len(df.columns)}")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python json_to_csv.py <input.json> [output.csv]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    json_to_csv(input_path, output_path)
