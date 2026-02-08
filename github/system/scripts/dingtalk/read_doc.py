#!/usr/bin/env python3
"""
读取钉钉文档内容

通过 alidocs.dingtalk.com 内部 API + cookie 认证获取文档下载链接，
下载 docx 后用 python-docx 解析文本。

用法:
  python read_doc.py <文档URL或dentryUuid> [--raw] [--save <output.txt>]

示例:
  python read_doc.py https://alidocs.dingtalk.com/i/nodes/b9Y4gmKWrPry3lynUQGE6v9PJGXn6lpz
  python read_doc.py b9Y4gmKWrPry3lynUQGE6v9PJGXn6lpz --save output.txt
  python read_doc.py b9Y4gmKWrPry3lynUQGE6v9PJGXn6lpz --raw

前置条件:
  1. pip install python-docx
  2. 需要有效的钉钉 cookie 文件 (通过 refresh_cookie.js 获取)

原理:
  开放 API 的 storage download 受 orgAuthLevelNotEnough 限制，
  但 alidocs.dingtalk.com 的内部 API 用浏览器 cookie 认证可以绕过。
  关键 API: /box/api/v1/file/download?spaceId={}&dentryId={}
  关键 API: /box/api/v2/dentry/info?dentryUuid={}
"""
import sys
import os
import json
import re
import argparse
import tempfile
import urllib.request
import urllib.error

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_COOKIE_FILE = os.path.join(SCRIPT_DIR, 'cookies.json')
PROXY = 'socks5://127.0.0.1:10808'
BASE_URL = 'https://alidocs.dingtalk.com'


def load_cookies(cookie_file):
    """从 Playwright 导出的 cookies.json 加载 cookie"""
    with open(cookie_file, 'r', encoding='utf-8') as f:
        cookies = json.load(f)
    # 筛选 alidocs 和 .dingtalk.com 域
    relevant = [c for c in cookies
                if c['domain'] in ('alidocs.dingtalk.com', '.dingtalk.com')]
    cookie_str = '; '.join(f"{c['name']}={c['value']}" for c in relevant)
    # 提取 XSRF token
    xsrf = next((c['value'] for c in relevant
                 if c['name'] == 'XSRF-TOKEN'), '')
    return cookie_str, xsrf


def api_get(path, cookie_str, xsrf):
    """调用 alidocs 内部 API (GET)"""
    url = BASE_URL + path if path.startswith('/') else path
    req = urllib.request.Request(url)
    req.add_header('Cookie', cookie_str)
    if xsrf:
        req.add_header('X-XSRF-TOKEN', xsrf)
    if PROXY:
        proxy = urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY})
        opener = urllib.request.build_opener(proxy)
    else:
        opener = urllib.request.build_opener()
    resp = opener.open(req, timeout=30)
    return json.loads(resp.read().decode('utf-8'))


def extract_uuid(url_or_uuid):
    """从 URL 或直接的 UUID 中提取 dentryUuid"""
    # URL 格式: https://alidocs.dingtalk.com/i/nodes/{uuid}
    m = re.search(r'/i/nodes/([A-Za-z0-9]+)', url_or_uuid)
    if m:
        return m.group(1)
    # 直接是 UUID
    if re.match(r'^[A-Za-z0-9]{20,}$', url_or_uuid):
        return url_or_uuid
    raise ValueError(f'无法解析 dentryUuid: {url_or_uuid}')


def get_dentry_info(uuid, cookie_str, xsrf):
    """获取文档的 spaceId 和 dentryId"""
    path = f'/box/api/v2/dentry/info?dentryUuid={uuid}&withParent=true'
    data = api_get(path, cookie_str, xsrf)
    if not data.get('isSuccess'):
        raise RuntimeError(f"获取文档信息失败: {data}")
    d = data['data']
    return {
        'spaceId': d['spaceId'],
        'dentryId': d['dentryId'],
        'name': d.get('name', ''),
        'contentType': d.get('contentType', ''),
        'extension': d.get('extension', ''),
        'fileSize': d.get('fileSize', 0),
        'dentryType': d.get('dentryType', ''),
        'dentryUuid': d.get('dentryUuid', uuid),
    }


def get_download_url(space_id, dentry_id, cookie_str, xsrf):
    """获取文件预签名下载 URL"""
    path = f'/box/api/v1/file/download?spaceId={space_id}&dentryId={dentry_id}'
    data = api_get(path, cookie_str, xsrf)
    if not data.get('isSuccess'):
        raise RuntimeError(f"获取下载链接失败: {data}")
    urls = data['data']['ossUrlPreSignatureInfo']['preSignUrls']
    if not urls:
        raise RuntimeError("下载链接为空")
    return urls[0]


def download_file(url, output_path):
    """下载文件到本地"""
    if PROXY:
        proxy = urllib.request.ProxyHandler({'https': PROXY, 'http': PROXY})
        opener = urllib.request.build_opener(proxy)
    else:
        opener = urllib.request.build_opener()
    resp = opener.open(url, timeout=60)
    content = resp.read()
    with open(output_path, 'wb') as f:
        f.write(content)
    return len(content)


def parse_docx(file_path):
    """解析 docx 文件，返回纯文本"""
    from docx import Document
    doc = Document(file_path)
    return '\n'.join(p.text for p in doc.paragraphs)


def list_children(uuid, cookie_str, xsrf):
    """列出文件夹下的子文档"""
    path = (f'/box/api/v2/dentry/list?dentryUuid={uuid}'
            f'&orderType=SORT_KEY&sortType=desc&pageSize=50')
    data = api_get(path, cookie_str, xsrf)
    if not data.get('isSuccess'):
        raise RuntimeError(f"列出子文档失败: {data}")
    items = data['data'].get('list', [])
    return [{
        'name': it.get('name', ''),
        'dentryUuid': it.get('dentryUuid', ''),
        'dentryType': it.get('dentryType', ''),
        'contentType': it.get('contentType', ''),
        'extension': it.get('extension', ''),
    } for it in items]


def read_dingtalk_doc(url_or_uuid, cookie_file=None, raw=False):
    """主函数：读取钉钉文档内容，返回文本"""
    cookie_file = cookie_file or DEFAULT_COOKIE_FILE
    if not os.path.exists(cookie_file):
        raise FileNotFoundError(
            f"Cookie 文件不存在: {cookie_file}\n"
            f"请先运行 refresh_cookie.js 获取 cookie")

    cookie_str, xsrf = load_cookies(cookie_file)
    uuid = extract_uuid(url_or_uuid)

    # Step 1: 获取文档信息
    info = get_dentry_info(uuid, cookie_str, xsrf)
    name = info['name']
    sys.stderr.write(f"文档: {name}\n")
    sys.stderr.write(f"类型: {info['contentType']} ({info['extension']})\n")
    sys.stderr.write(f"大小: {info['fileSize']} bytes\n")

    # 如果是文件夹，列出子文档
    if info['dentryType'] == 'folder':
        children = list_children(uuid, cookie_str, xsrf)
        sys.stderr.write(f"\n文件夹包含 {len(children)} 个文档:\n")
        for c in children:
            sys.stderr.write(f"  [{c['extension'] or c['contentType']}]"
                             f" {c['name']} ({c['dentryUuid']})\n")
        return None

    # Step 2: 获取下载链接
    dl_url = get_download_url(info['spaceId'], info['dentryId'],
                              cookie_str, xsrf)
    sys.stderr.write("下载链接已获取\n")

    # Step 3: 下载文件
    ext = info.get('extension', 'docx')
    tmp = tempfile.NamedTemporaryFile(suffix=f'.{ext}', delete=False)
    tmp.close()
    try:
        size = download_file(dl_url, tmp.name)
        sys.stderr.write(f"已下载: {size} bytes\n")

        # Step 4: 解析内容
        if ext in ('docx', 'doc'):
            text = parse_docx(tmp.name)
            if raw:
                return text
            return f"# {name}\n\n{text}"
        else:
            sys.stderr.write(f"不支持解析 .{ext}，文件已保存到 {tmp.name}\n")
            return None
    finally:
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)


def main():
    parser = argparse.ArgumentParser(
        description='读取钉钉文档内容 (通过内部 API + cookie 认证)')
    parser.add_argument('url', help='文档 URL 或 dentryUuid')
    parser.add_argument('--raw', action='store_true',
                        help='输出纯文本，不加标题')
    parser.add_argument('--save', metavar='FILE',
                        help='保存到文件')
    parser.add_argument('--cookies', metavar='PATH',
                        help=f'cookie 文件路径 (默认: {DEFAULT_COOKIE_FILE})')
    parser.add_argument('--no-proxy', action='store_true',
                        help='不使用代理')
    args = parser.parse_args()

    if args.no_proxy:
        global PROXY
        PROXY = None

    try:
        text = read_dingtalk_doc(args.url, args.cookies, args.raw)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        sys.stderr.write(f"错误: {e}\n")
        sys.exit(1)

    if text is None:
        sys.exit(0)

    if args.save:
        with open(args.save, 'w', encoding='utf-8') as f:
            f.write(text)
        sys.stderr.write(f"已保存到 {args.save}\n")
    else:
        sys.stdout.reconfigure(encoding='utf-8')
        print(text)


if __name__ == '__main__':
    main()
