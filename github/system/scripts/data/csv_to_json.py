#!/usr/bin/env python3
"""CSV 转 JSON"""
import sys
import pandas as pd

def csv_to_json(input_path, output_path=None):
    """
    CSV 转 JSON

    Args:
        input_path: CSV 文件路径
        output_path: JSON 输出路径，默认同名 .json
    """
    try:
        if not output_path:
            output_path = input_path.rsplit('.', 1)[0] + '.json'

        df = pd.read_csv(input_path)
        df.to_json(output_path, orient='records', force_ascii=False, indent=2)
        print(f"转换完成: {output_path}")
        print(f"记录数: {len(df)}")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python csv_to_json.py <input.csv> [output.json]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    csv_to_json(input_path, output_path)
