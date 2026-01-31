#!/usr/bin/env python3
"""写入 Excel 文件"""
import sys
import json
import pandas as pd

def write_excel(output_path, data, sheet_name="Sheet1"):
    """
    写入 Excel 文件

    Args:
        output_path: 输出文件路径
        data: JSON 格式数据或 CSV 文件路径
        sheet_name: 工作表名称
    """
    try:
        if data.endswith('.json'):
            with open(data, 'r', encoding='utf-8') as f:
                records = json.load(f)
            df = pd.DataFrame(records)
        elif data.endswith('.csv'):
            df = pd.read_csv(data)
        else:
            records = json.loads(data)
            df = pd.DataFrame(records)

        df.to_excel(output_path, sheet_name=sheet_name, index=False)
        print(f"已保存到: {output_path}")
        print(f"行数: {len(df)}, 列数: {len(df.columns)}")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python write_excel.py <output.xlsx> <data.json|data.csv|json_string>")
        sys.exit(1)

    output_path = sys.argv[1]
    data = sys.argv[2]
    sheet_name = sys.argv[3] if len(sys.argv) > 3 else "Sheet1"
    write_excel(output_path, data, sheet_name)
