#!/usr/bin/env python3
"""批量重命名文件"""
import sys
import re
from pathlib import Path

def batch_rename(directory, pattern, replacement, dry_run=True):
    """批量重命名文件"""
    try:
        path = Path(directory)
        files = list(path.iterdir())
        renamed = 0

        for f in files:
            if f.is_file():
                new_name = re.sub(pattern, replacement, f.name)
                if new_name != f.name:
                    new_path = f.parent / new_name
                    if dry_run:
                        print(f"[预览] {f.name} -> {new_name}")
                    else:
                        f.rename(new_path)
                        print(f"[重命名] {f.name} -> {new_name}")
                    renamed += 1

        print(f"\n{'预览' if dry_run else '完成'}: {renamed} 个文件")
        if dry_run:
            print("添加 --run 参数执行实际重命名")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("用法: python batch_rename.py <directory> <pattern> <replacement> [--run]")
        print("示例: python batch_rename.py ./files 'old' 'new' --run")
        sys.exit(1)

    directory = sys.argv[1]
    pattern = sys.argv[2]
    replacement = sys.argv[3]
    dry_run = '--run' not in sys.argv
    batch_rename(directory, pattern, replacement, dry_run)
