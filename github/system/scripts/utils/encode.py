#!/usr/bin/env python3
"""文件编码转换"""
import sys
from pathlib import Path

def convert_encoding(input_path, output_path=None, from_enc='gbk', to_enc='utf-8'):
    """转换文件编码"""
    try:
        if not output_path:
            p = Path(input_path)
            output_path = str(p.parent / f"{p.stem}_{to_enc}{p.suffix}")

        with open(input_path, 'r', encoding=from_enc) as f:
            content = f.read()

        with open(output_path, 'w', encoding=to_enc) as f:
            f.write(content)

        print(f"转换完成: {output_path}")
        print(f"编码: {from_enc} -> {to_enc}")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python encode.py <input> [output] [from_enc] [to_enc]")
        print("默认: gbk -> utf-8")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    from_enc = sys.argv[3] if len(sys.argv) > 3 else 'gbk'
    to_enc = sys.argv[4] if len(sys.argv) > 4 else 'utf-8'
    convert_encoding(input_path, output_path, from_enc, to_enc)
