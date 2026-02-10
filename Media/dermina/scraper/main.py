"""主入口：串联全流程

浏览器策略：通过 CDP 端口复用已有浏览器实例，脚本结束不关闭浏览器。
首次运行会启动 chromium 并监听 CDP 端口，后续运行直接连接。
"""
import sys
import asyncio
import argparse

# 强制 stdout 不缓冲，后台运行时也能实时看到日志
sys.stdout.reconfigure(line_buffering=True)

from playwright.async_api import async_playwright
from .config import (
    WX_STORE_LOGIN,
    HEADLESS,
    VIEWPORT,
    PAGE_LOAD_TIMEOUT_MS,
    DATA_DIR,
    DEFAULT_PAGES,
    CDP_PORT,
)
from .cookie_manager import load_cookies, ensure_login
from .navigator import navigate_to_talent_square, apply_filters
from .extractor import extract_talent_list, get_contact_info, go_next_page


def parse_args():
    parser = argparse.ArgumentParser(description="微信小店达人采集")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--skip-feishu", action="store_true")
    parser.add_argument("--pages", type=int, default=DEFAULT_PAGES)
    parser.add_argument("--no-contact", action="store_true")
    parser.add_argument("--max-contact", type=int, default=0,
                        help="每页最多提取联系方式数量，0=全部")
    return parser.parse_args()


async def get_browser(p):
    """优先 CDP 连接已有浏览器，连不上则用 subprocess 启动独立进程"""
    import subprocess, time, socket
    cdp_url = f"http://127.0.0.1:{CDP_PORT}"

    # 检测端口是否已有浏览器在监听
    def _port_open():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(("127.0.0.1", CDP_PORT)) == 0

    if not _port_open():
        # 用 subprocess 启动独立 chromium（脚本退出后浏览器不关）
        chrome_path = p.chromium.executable_path
        user_data = str(DATA_DIR / "chrome_profile")
        cmd = [
            chrome_path,
            f"--remote-debugging-port={CDP_PORT}",
            f"--user-data-dir={user_data}",
            "--no-first-run",
            "--no-default-browser-check",
            f"--window-size={VIEWPORT['width']},{VIEWPORT['height']}",
        ]
        subprocess.Popen(cmd)
        print(f"[browser] 启动独立 chromium (CDP:{CDP_PORT})")
        # 等待端口就绪
        for _ in range(30):
            if _port_open():
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("chromium 启动超时")

    browser = await p.chromium.connect_over_cdp(cdp_url)
    print(f"[browser] 已连接 (CDP:{CDP_PORT})")
    return browser


async def run(args):
    """主流程：浏览器在脚本结束后保持打开"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    all_talents = []

    async with async_playwright() as p:
        browser = await get_browser(p)
        contexts = browser.contexts
        if contexts:
            context = contexts[0]
        else:
            context = await browser.new_context(viewport=VIEWPORT)
        # 复用已有 tab 或新开
        pages = context.pages
        page = pages[0] if pages else await context.new_page()
        page.set_default_timeout(PAGE_LOAD_TIMEOUT_MS)

        # 1. 登录
        print("=" * 40)
        print("步骤 1/4: 登录微信小店")
        print("=" * 40)
        await load_cookies(context)
        await page.goto(WX_STORE_LOGIN, timeout=PAGE_LOAD_TIMEOUT_MS)
        await ensure_login(page, context)

        # 2. 导航到达人广场
        print("=" * 40)
        print("步骤 2/4: 导航到达人广场")
        print("=" * 40)
        ok = await navigate_to_talent_square(page)
        if not ok:
            print("[error] 导航失败，浏览器保持打开")
            return

        # 3. 筛选排序
        await apply_filters(page)

        # 4. 逐页采集
        print("=" * 40)
        print(f"步骤 3/4: 采集达人信息（{args.pages} 页）")
        print("=" * 40)
        for pg in range(args.pages):
            print(f"\n--- 第 {pg + 1}/{args.pages} 页 ---")
            talents = await extract_talent_list(page)

            # 逐个获取联系方式（步骤6-9）
            # 详情会在新 tab 打开，列表页 tab 不变
            if not args.no_contact and talents:
                rows = page.locator("table tbody tr")
                row_count = await rows.count()
                limit = args.max_contact or len(talents)
                for j, t in enumerate(talents):
                    if j >= limit or j >= row_count:
                        break
                    name = t.get("name", "?")
                    print(f"  [{j+1}/{limit}] {name}")
                    contact = await get_contact_info(
                        page, rows.nth(j)
                    )
                    t.update(contact)

            all_talents.extend(talents)
            if pg < args.pages - 1:
                has_next = await go_next_page(page)
                if not has_next:
                    print("[info] 没有更多页了")
                    break

        # 5. 写入飞书
        if not args.skip_feishu and all_talents:
            print("=" * 40)
            print("步骤 4/4: 写入飞书多维表格")
            print("=" * 40)
            from .feishu_writer import write_talents
            write_talents(all_talents)
        elif args.skip_feishu:
            print("[info] 已跳过飞书写入")
            for i, t in enumerate(all_talents[:5]):
                print(f"  {i+1}. {t.get('name','?')}"
                      f" | {t.get('fans','')}"
                      f" | {t.get('sales','')}")
            if len(all_talents) > 5:
                print(f"  ... 共 {len(all_talents)} 条")

        print(f"\n[done] 共采集 {len(all_talents)} 条，浏览器保持打开")
        # 不关闭浏览器，脚本正常退出即可


def main():
    args = parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
