"""主入口：串联全流程

浏览器策略：通过 CDP 端口复用已有浏览器实例，脚本结束不关闭浏览器。
首次运行会启动 chromium 并监听 CDP 端口，后续运行直接连接。
"""
import sys
import asyncio
import argparse
from pathlib import Path

# 强制 stdout 不缓冲，后台运行时也能实时看到日志
sys.stdout.reconfigure(line_buffering=True)

from playwright.async_api import async_playwright
from .config import (
    WX_STORE_LOGIN,
    HEADLESS,
    VIEWPORT,
    PAGE_LOAD_TIMEOUT_MS,
    DATA_DIR,
    CDP_PORT,
    # 采集参数（来自 config.yaml，CLI 参数可覆盖）
    TARGET,
    MAX_PAGES,
    USE_FEISHU,
    EXTRACT_CONTACT,
    EXTRACT_DETAIL,
)
from .cookie_manager import load_cookies, ensure_login
from .navigator import navigate_to_talent_square, apply_filters
from .extractor import extract_talent_list, get_detail_info, go_next_page


def parse_args():
    """解析命令行参数，未指定时使用 config.yaml 中的默认值"""
    parser = argparse.ArgumentParser(description="微信小店达人采集")
    parser.add_argument("--target", type=int, default=TARGET,
                        help=f"目标采集新达人数量（默认 {TARGET}）")
    parser.add_argument("--pages", type=int, default=MAX_PAGES,
                        help=f"最大翻页数（默认 {MAX_PAGES}）")
    parser.add_argument("--no-feishu", action="store_true",
                        help="不写飞书，仅终端打印结果（覆盖配置文件）")
    parser.add_argument("--no-contact", action="store_true",
                        help="不提取联系方式（覆盖配置文件）")
    args = parser.parse_args()
    # CLI 的 --no-xxx 标志只能关闭功能，不能开启（开启靠 config.yaml）
    args.use_feishu = USE_FEISHU and not args.no_feishu
    args.extract_contact = EXTRACT_CONTACT and not args.no_contact
    return args


def _find_chrome() -> str:
    """查找系统 Chrome/Chromium 路径（打包后不能用 Playwright 自带的）

    查找顺序：
    1. config.yaml 中 browser.chrome_path（用户手动指定）
    2. 系统 PATH 中的 chrome
    3. Windows 常见安装路径
    """
    import shutil
    from .config import _browser as _browser_cfg

    # 1. 用户在 config.yaml 中指定的路径
    custom = _browser_cfg.get("chrome_path", "")
    if custom and Path(custom).exists():
        return custom

    # 2. 系统 PATH
    for name in ("chrome", "chromium", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found

    # 3. Windows 常见安装路径
    candidates = [
        Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe",
        Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
        Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"),
    ]
    for p in candidates:
        if p.exists():
            return str(p)

    raise FileNotFoundError(
        "未找到 Chrome 浏览器，请在 config.yaml 的 browser.chrome_path 中指定路径"
    )


async def get_browser(p):
    """优先 CDP 连接已有浏览器，连不上则启动独立 Chrome 进程"""
    import subprocess, time, socket
    cdp_url = f"http://127.0.0.1:{CDP_PORT}"

    def _port_open():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(("127.0.0.1", CDP_PORT)) == 0

    if not _port_open():
        # 优先用系统 Chrome，回退到 Playwright 自带的
        try:
            chrome_path = _find_chrome()
        except FileNotFoundError:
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
        print(f"[browser] 启动 Chrome (CDP:{CDP_PORT})")
        print(f"[browser] 路径: {chrome_path}")
        for _ in range(30):
            if _port_open():
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Chrome 启动超时")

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

        # 读取飞书已有达人（用于去重）
        existing_names = set()
        if args.use_feishu:
            from .feishu_writer import get_existing_names
            existing_names = get_existing_names()

        # 4. 逐页采集（自动翻页直到凑够目标数量）
        target = args.target
        max_pages = args.pages
        print("=" * 40)
        print(f"步骤 3/4: 采集新达人（目标 {target} 条，最多翻 {max_pages} 页）")
        print("=" * 40)
        skipped_total = 0
        extract_contact = args.extract_contact
        pg = 0
        while len(all_talents) < target and pg < max_pages:
            pg += 1
            print(f"\n--- 第 {pg}/{max_pages} 页 ---")
            talents = await extract_talent_list(page)

            # 过滤已存在的达人
            new_talents = []
            page_skipped = 0
            for t in talents:
                if t.get("name") in existing_names:
                    page_skipped += 1
                else:
                    new_talents.append(t)
            skipped_total += page_skipped
            if page_skipped:
                print(f"[info] 本页跳过 {page_skipped} 个已存在，"
                      f"新达人 {len(new_talents)} 个")

            # 只提取还需要的数量
            need = target - len(all_talents)
            to_process = new_talents[:need]

            if to_process:
                rows = page.locator("table tbody tr")
                row_count = await rows.count()
                # 建立 name→row_index 映射
                name_to_idx = {}
                for j in range(row_count):
                    card = rows.nth(j)
                    text = await card.inner_text()
                    first_line = text.split("\n")[0].strip()
                    name_to_idx[first_line] = j

                for i, t in enumerate(to_process):
                    name = t.get("name", "?")
                    idx = name_to_idx.get(name)
                    if idx is None:
                        continue
                    cur = len(all_talents) + i + 1
                    print(f"  [{cur}/{target}] {name}")
                    detail = await get_detail_info(
                        page, rows.nth(idx),
                        extract_contact=extract_contact,
                    )
                    t.update(detail)

                all_talents.extend(to_process)
                # 已采集的也加入去重集合
                for t in to_process:
                    existing_names.add(t.get("name", ""))

            print(f"[info] 已采集 {len(all_talents)}/{target} 条")
            if len(all_talents) >= target:
                break
            # 自动翻页
            has_next = await go_next_page(page)
            if not has_next:
                print("[info] 没有更多页了")
                break

        # 5. 写入飞书
        if args.use_feishu and all_talents:
            print("=" * 40)
            print("步骤 4/4: 写入飞书多维表格")
            print("=" * 40)
            from .feishu_writer import write_talents
            write_talents(all_talents)
        elif not args.use_feishu:
            print("[info] 已跳过飞书写入")
            for i, t in enumerate(all_talents[:5]):
                print(f"  {i+1}. {t.get('name','?')}"
                      f" | 粉丝:{t.get('fans','')}"
                      f" | 带货:{t.get('sales','')}"
                      f" | 直播:{t.get('live_sales','')}"
                      f" | 短视频:{t.get('video_sales','')}")
            if len(all_talents) > 5:
                print(f"  ... 共 {len(all_talents)} 条")

        print(f"\n[done] 共采集 {len(all_talents)} 条，浏览器保持打开")
        # 不关闭浏览器，脚本正常退出即可


def main():
    args = parse_args()
    try:
        asyncio.run(run(args))
    except Exception as e:
        print(f"\n[错误] {e}")
    finally:
        input("\n按回车键退出...")


if __name__ == "__main__":
    main()
