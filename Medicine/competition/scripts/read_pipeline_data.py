#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""读取医药魔方管线数据"""

import pandas as pd
import sys
import json

def read_excel_data(file_path):
    """读取 Excel 文件并返回数据"""
    df = pd.read_excel(file_path)

    # 打印基本信息
    print(f"数据形状: {df.shape}")
    print(f"\n列名:")
    for i, col in enumerate(df.columns):
        print(f"  {i}: {col}")

    return df

def filter_hemophilia_a(df):
    """筛选血友病A相关数据"""
    # 查找适应症列
    indication_cols = [col for col in df.columns if '适应症' in col or 'indication' in col.lower()]

    if not indication_cols:
        print("\n未找到适应症列")
        return None

    indication_col = indication_cols[0]
    print(f"\n使用列: {indication_col}")

    # 筛选血友病A
    hemophilia_df = df[df[indication_col].astype(str).str.contains('血友病A|Hemophilia A', case=False, na=False)]

    print(f"\n血友病A相关记录数: {len(hemophilia_df)}")

    return hemophilia_df

def main():
    file_path = sys.argv[1] if len(sys.argv) > 1 else 'NextPharma-基础查询-药品数据-20250504.xlsx'

    df = read_excel_data(file_path)
    hemophilia_df = filter_hemophilia_a(df)

    if hemophilia_df is not None and len(hemophilia_df) > 0:
        # 显示关键列
        key_cols = []
        for col in df.columns:
            if any(keyword in col for keyword in ['药品', '靶点', '公司', '适应症', '阶段', '状态']):
                key_cols.append(col)

        print(f"\n关键列: {key_cols}")
        print("\n前20条数据:")
        print(hemophilia_df[key_cols].head(20).to_string())

        # 保存为 JSON
        output_file = 'hemophilia_a_pipelines.json'
        hemophilia_df.to_json(output_file, orient='records', force_ascii=False, indent=2)
        print(f"\n数据已保存到: {output_file}")

if __name__ == '__main__':
    main()
