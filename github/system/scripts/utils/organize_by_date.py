"""
按拍摄日期整理照片/视频
读取 EXIF 信息获取拍摄日期，按日期分类到子文件夹
"""
import os
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from PIL import Image
from PIL.ExifTags import TAGS

IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.dng', '.tiff', '.tif', '.heic', '.heif'}
VIDEO_EXTS = {'.mp4', '.mov', '.avi', '.mkv', '.m4v', '.3gp'}


def get_exif_date(filepath: Path) -> str | None:
    """从 EXIF 获取拍摄日期，返回 YYYY-MM-DD 格式"""
    try:
        with Image.open(filepath) as img:
            exif = img._getexif()
            if not exif:
                return None
            for tag_id, value in exif.items():
                tag = TAGS.get(tag_id, tag_id)
                if tag == 'DateTimeOriginal':
                    # 格式: "2024:01:15 10:30:00"
                    dt = datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
                    return dt.strftime('%Y-%m-%d')
    except Exception:
        pass
    return None


def get_file_date(filepath: Path) -> str:
    """获取文件修改日期作为备选"""
    mtime = filepath.stat().st_mtime
    return datetime.fromtimestamp(mtime).strftime('%Y-%m-%d')


def main():
    parser = argparse.ArgumentParser(description='按拍摄日期整理照片')
    parser.add_argument('source', help='源目录')
    parser.add_argument('--dry-run', action='store_true', help='预览模式')
    parser.add_argument('--use-mtime', action='store_true', help='无 EXIF 时使用文件修改时间')
    args = parser.parse_args()

    source_dir = Path(args.source)
    if not source_dir.exists():
        print(f"错误: 目录不存在: {source_dir}")
        return

    # 统计
    stats = {'exif': 0, 'mtime': 0, 'skipped': 0, 'moved': 0}
    date_files = {}  # {date: [files]}

    print(f"扫描目录: {source_dir}")
    files = list(source_dir.glob('*'))
    files = [f for f in files if f.is_file()]
    print(f"找到 {len(files)} 个文件")

    for filepath in files:
        ext = filepath.suffix.lower()
        date = None
        source = None

        if ext in IMAGE_EXTS:
            date = get_exif_date(filepath)
            if date:
                source = 'exif'
                stats['exif'] += 1

        if not date and args.use_mtime and ext in (IMAGE_EXTS | VIDEO_EXTS):
            date = get_file_date(filepath)
            source = 'mtime'
            stats['mtime'] += 1

        if date:
            if date not in date_files:
                date_files[date] = []
            date_files[date].append((filepath, source))
        else:
            stats['skipped'] += 1

    print(f"\n统计:")
    print(f"  EXIF 日期: {stats['exif']} 个")
    print(f"  修改时间: {stats['mtime']} 个")
    print(f"  跳过: {stats['skipped']} 个")
    print(f"  日期分组: {len(date_files)} 个")

    if args.dry_run:
        print("\n[预览] 前 10 个日期分组:")
        for i, (date, files) in enumerate(sorted(date_files.items())[:10]):
            print(f"  {date}: {len(files)} 个文件")
        return

    # 移动文件
    for date, files in date_files.items():
        dest_dir = source_dir / date
        dest_dir.mkdir(exist_ok=True)
        for filepath, _ in files:
            dest_path = dest_dir / filepath.name
            if dest_path.exists():
                base, ext = dest_path.stem, dest_path.suffix
                i = 1
                while dest_path.exists():
                    dest_path = dest_dir / f"{base}_{i}{ext}"
                    i += 1
            shutil.move(str(filepath), str(dest_path))
            stats['moved'] += 1

    print(f"\n完成! 移动了 {stats['moved']} 个文件到 {len(date_files)} 个日期文件夹")


if __name__ == '__main__':
    main()
