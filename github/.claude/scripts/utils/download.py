#!/usr/bin/env python3
"""下载文件"""
import sys
import requests
from pathlib import Path

PROXIES = {
    'http': 'http://127.0.0.1:10808',
    'https': 'http://127.0.0.1:10808'
}

def download(url, output_path=None, use_proxy=False):
    """下载文件"""
    try:
        if not output_path:
            output_path = url.split('/')[-1].split('?')[0]

        proxies = PROXIES if use_proxy else None
        response = requests.get(url, proxies=proxies, stream=True, timeout=60)
        response.raise_for_status()

        total_size = int(response.headers.get('content-length', 0))
        with open(output_path, 'wb') as f:
            downloaded = 0
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
                if total_size:
                    percent = downloaded * 100 // total_size
                    print(f"\r下载中: {percent}%", end='')

        print(f"\n下载完成: {output_path}")
        print(f"文件大小: {Path(output_path).stat().st_size / 1024:.1f} KB")
    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python download.py <url> [output] [--proxy]")
        sys.exit(1)

    url = sys.argv[1]
    output_path = None
    use_proxy = '--proxy' in sys.argv

    for arg in sys.argv[2:]:
        if arg != '--proxy':
            output_path = arg
            break

    download(url, output_path, use_proxy)
