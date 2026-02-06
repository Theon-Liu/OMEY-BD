"""
按文件名日期前缀整理文件
支持格式: 20200410_xxx, 2020-04-10_xxx, 20200410-xxx 等
"""
import os
import re
import shutil
import argparse
from pathlib import Path

# 匹配多种日期格式
DATE_PATTERNS = [
    re.compile(r'^(\d{4})(\d{2})(\d{2})[_\-]'),           # 20200410_xxx
    re.compile(r'^[A-Za-z]+[_\-](\d{4})(\d{2})(\d{2})[_\-]'),  # IMG_20220910_xxx, VID_20220910_xxx
]


def parse_date_from_name(filename: str) -> str | None:
    """从文件名解析日期，返回 YYYY-MM-DD 格式"""
    for pattern in DATE_PATTERNS:
        match = pattern.match(filename)
        if match:
            year, month, day = match.groups()
            # 简单校验日期合理性
            if 1990 <= int(year) <= 2030 and 1 <= int(month) <= 12 and 1 <= int(day) <= 31:
                return f"{year}-{month}-{day}"
    return None


def main():
    parser = argparse.ArgumentParser(description='按文件名日期前缀整理文件')
    parser.add_argument('source', help='源目录')
    parser.add_argument('--dry-run', action='store_true', help='预览模式')
    args = parser.parse_args()

    source_dir = Path(args.source)
    if not source_dir.exists():
        print(f"错误: 目录不存在: {source_dir}")
        return

    # 只处理目录下的文件（不递归进子目录）
    files = [f for f in source_dir.iterdir() if f.is_file()]
    print(f"扫描目录: {source_dir}")
    print(f"找到 {len(files)} 个文件")

    date_files = {}  # {date: [files]}
    skipped = 0

    for filepath in files:
        date = parse_date_from_name(filepath.name)
        if date:
            if date not in date_files:
                date_files[date] = []
            date_files[date].append(filepath)
        else:
            skipped += 1

    print(f"\n可按日期分类: {sum(len(v) for v in date_files.values())} 个")
    print(f"日期分组: {len(date_files)} 个")
    print(f"跳过: {skipped} 个")

    if not date_files:
        print("没有可分类的文件")
        return

    if args.dry_run:
        print("\n[预览] 前 15 个日期分组:")
        for date, files in sorted(date_files.items())[:15]:
            print(f"  {date}: {len(files)} 个文件")
            for f in files[:2]:
                print(f"    - {f.name}")
            if len(files) > 2:
                print(f"    ... 还有 {len(files) - 2} 个")
        return

    # 移动文件
    moved = 0
    for date, files in date_files.items():
        dest_dir = source_dir / date
        dest_dir.mkdir(exist_ok=True)
        for filepath in files:
            dest_path = dest_dir / filepath.name
            if dest_path.exists():
                base, ext = dest_path.stem, dest_path.suffix
                i = 1
                while dest_path.exists():
                    dest_path = dest_dir / f"{base}_{i}{ext}"
                    i += 1
            shutil.move(str(filepath), str(dest_path))
            moved += 1

    print(f"\n完成! 移动了 {moved} 个文件到 {len(date_files)} 个日期文件夹")


if __name__ == '__main__':
    main()
