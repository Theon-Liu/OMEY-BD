"""
移动独有文件脚本
比较两个目录，将源目录中有但目标目录中没有的文件移动到指定目录
判断相同文件的标准：文件名相同 AND 文件大小相同
"""
import os
import shutil
import argparse
from pathlib import Path
from collections import defaultdict


def get_files_info(directory: Path) -> dict:
    """获取目录下所有文件的信息，返回 {(文件名, 大小): [路径列表]}"""
    files = defaultdict(list)
    for root, _, filenames in os.walk(directory):
        for filename in filenames:
            filepath = Path(root) / filename
            try:
                size = filepath.stat().st_size
                files[(filename, size)].append(filepath)
            except OSError as e:
                print(f"警告: 无法读取文件 {filepath}: {e}")
    return files


def main():
    parser = argparse.ArgumentParser(description='移动独有文件')
    parser.add_argument('source', help='源目录（要检查的目录）')
    parser.add_argument('compare', help='比较目录（参照目录）')
    parser.add_argument('dest', help='目标目录（移动到这里）')
    parser.add_argument('--dry-run', action='store_true', help='只显示要移动的文件，不实际移动')
    args = parser.parse_args()

    source_dir = Path(args.source)
    compare_dir = Path(args.compare)
    dest_dir = Path(args.dest)

    if not source_dir.exists():
        print(f"错误: 源目录不存在: {source_dir}")
        return
    if not compare_dir.exists():
        print(f"错误: 比较目录不存在: {compare_dir}")
        return

    print(f"扫描源目录: {source_dir}")
    source_files = get_files_info(source_dir)
    print(f"  找到 {sum(len(v) for v in source_files.values())} 个文件")

    print(f"扫描比较目录: {compare_dir}")
    compare_files = get_files_info(compare_dir)
    print(f"  找到 {sum(len(v) for v in compare_files.values())} 个文件")

    # 找出源目录独有的文件
    unique_files = []
    for key, paths in source_files.items():
        if key not in compare_files:
            unique_files.extend(paths)

    print(f"\n源目录独有文件: {len(unique_files)} 个")

    if not unique_files:
        print("没有需要移动的文件")
        return

    if args.dry_run:
        print("\n[预览模式] 将要移动的文件:")
        for f in unique_files[:20]:
            print(f"  {f}")
        if len(unique_files) > 20:
            print(f"  ... 还有 {len(unique_files) - 20} 个文件")
        return

    # 创建目标目录
    dest_dir.mkdir(parents=True, exist_ok=True)

    # 移动文件
    moved = 0
    for filepath in unique_files:
        dest_path = dest_dir / filepath.name
        # 处理重名
        if dest_path.exists():
            base = dest_path.stem
            ext = dest_path.suffix
            i = 1
            while dest_path.exists():
                dest_path = dest_dir / f"{base}_{i}{ext}"
                i += 1
        try:
            shutil.move(str(filepath), str(dest_path))
            moved += 1
            if moved % 100 == 0:
                print(f"已移动 {moved} 个文件...")
        except Exception as e:
            print(f"移动失败 {filepath}: {e}")

    print(f"\n完成! 共移动 {moved} 个文件到 {dest_dir}")


if __name__ == '__main__':
    main()
