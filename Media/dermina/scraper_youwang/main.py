"""主入口：友望数据达人采集全流程

浏览器策略：通过 CDP 端口复用已有浏览器实例，脚本结束不关闭浏览器。
"""
import sys
import asyncio
import argparse

sys.stdout.reconfigure(line_buffering=True)

from playwright.async_api import async_playwright
from .config import (
    YW_BASE,
    YW_LOGIN_URL,
    HEADLESS,
    VIEWPORT,
    PAGE_LOAD_TIMEOUT_MS,
    DATA_DIR,
    CDP_PORT,
    CHROME_PATH,
    # 采集参数（来自 config.yaml，CLI 参数可覆盖）
    TARGET,
    DEFAULT_PAGES,
    USE_FEISHU,
    EXTRACT_CONTACT,
)
from .cookie_manager import load_cookies, ensure_login
from .navigator import navigate_to_rank
from .extractor import (
    extract_talent_list, get_contact_info, go_next_page,
)


def parse_args():
    """解析命令行参数，未指定时使用 config.yaml 中的默认值"""
    parser = argparse.ArgumentParser(
        description="友望数据达人采集"
    )
    parser.add_argument("--target", type=int, default=TARGET,
                        help=f"目标采集新达人数量（默认 {TARGET}）")
    parser.add_argument("--pages", type=int, default=DEFAULT_PAGES,
                        help=f"最大翻页数（默认 {DEFAULT_PAGES}）")
    parser.add_argument("--no-feishu", action="store_true",
                        help="不写飞书，仅终端打印结果（覆盖配置文件）")
    parser.add_argument("--no-contact", action="store_true",
                        help="不提取详情页简介（覆盖配置文件）")
    parser.add_argument(
        "--max-contact", type=int, default=0,
        help="每页最多提取联系方式数量，0=全部",
    )
    args = parser.parse_args()
    # CLI 的 --no-xxx 标志只能关闭功能，不能开启（开启靠 config.yaml）
    args.use_feishu = USE_FEISHU and not args.no_feishu
    args.extract_contact = EXTRACT_CONTACT and not args.no_contact
    return args


def _find_chrome(p, shutil):
    """查找 Chrome 可执行文件路径"""
    from pathlib import Path
    import os

    # 1. config.yaml 中用户手动指定
    if CHROME_PATH:
        cp = Path(CHROME_PATH)
        if cp.exists():
            return str(cp)
        print(f"[warn] config.yaml 指定的 chrome_path 不存在: {CHROME_PATH}")

    # 2. Playwright 自带 chromium（开发环境）
    try:
        pw_path = p.chromium.executable_path
        if pw_path and Path(pw_path).exists():
            return pw_path
    except Exception:
        pass

    # 3. PATH 中查找
    for name in ("chrome", "chromium", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found

    # 4. Windows 常见安装路径
    candidates = [
        Path(os.environ.get("PROGRAMFILES", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)

    raise FileNotFoundError(
        "找不到 Chrome 浏览器。请在 config.yaml 中设置 browser.chrome_path，"
        "例如: chrome_path: 'C:/Program Files/Google/Chrome/Application/chrome.exe'"
    )


async def get_browser(p):
    """优先 CDP 连接已有浏览器，连不上则启动独立进程"""
    import subprocess, time, socket, shutil
    cdp_url = f"http://127.0.0.1:{CDP_PORT}"

    def _port_open():
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            return s.connect_ex(("127.0.0.1", CDP_PORT)) == 0

    if not _port_open():
        chrome_path = _find_chrome(p, shutil)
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
    """主流程"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    all_talents = []

    async with async_playwright() as p:
        browser = await get_browser(p)
        contexts = browser.contexts
        if contexts:
            context = contexts[0]
        else:
            context = await browser.new_context(viewport=VIEWPORT)
        pages = context.pages
        # 关闭多余页面，只保留一个
        if len(pages) > 1:
            for extra in pages[1:]:
                try:
                    await extra.close()
                except Exception:
                    pass
            pages = context.pages
        page = pages[0] if pages else await context.new_page()
        page.set_default_timeout(PAGE_LOAD_TIMEOUT_MS)

        # 1. 登录
        print("=" * 40)
        print("步骤 1/4: 登录友望数据")
        print("=" * 40)
        await load_cookies(context)
        # 导航到内页（非营销首页），内页有"工作台"等已登录标志
        await page.goto(YW_LOGIN_URL, timeout=PAGE_LOAD_TIMEOUT_MS)
        await ensure_login(page, context)

        # 2. 导航到直播带货榜
        print("=" * 40)
        print("步骤 2/4: 导航到直播带货榜")
        print("=" * 40)
        ok = await navigate_to_rank(page)
        if not ok:
            print("[error] 导航失败，浏览器保持打开")
            return

        # 读取飞书已有达人（用于去重）
        existing_names = set()
        if args.use_feishu:
            from .feishu_writer import get_existing_names
            existing_names = get_existing_names()

        # 3. 逐页采集（自动翻页直到凑够目标数量）
        target = args.target
        max_pages = args.pages
        extract_contact = args.extract_contact
        print("=" * 40)
        print(f"步骤 3/4: 采集新达人（目标 {target} 条，最多翻 {max_pages} 页）")
        print("=" * 40)
        skipped_total = 0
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

            # 获取联系方式（详情页简介）
            if extract_contact and to_process:
                rows = page.locator(".list-row")
                row_count = await rows.count()
                limit = args.max_contact or len(to_process)
                for j, t in enumerate(to_process):
                    if j >= limit:
                        break
                    name = t.get("name", "?")
                    # 找到对应行
                    row_idx = None
                    for ri in range(row_count):
                        text = await rows.nth(ri).inner_text()
                        if name in text:
                            row_idx = ri
                            break
                    if row_idx is None:
                        continue
                    cur = len(all_talents) + j + 1
                    print(f"  [{cur}/{target}] {name}")
                    contact = await get_contact_info(
                        page, rows.nth(row_idx))
                    t.update(contact)

            all_talents.extend(to_process)
            # 已采集的也加入去重集合
            for t in to_process:
                existing_names.add(t.get("name", ""))

            print(f"[info] 已采集 {len(all_talents)}/{target} 条"
                  f"（跳过 {skipped_total} 个重复）")
            if len(all_talents) >= target:
                break
            # 自动翻页
            has_next = await go_next_page(page, pg - 1)
            if not has_next:
                print("[info] 没有更多页了")
                break

        # 4. 写入飞书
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
                      f" | 排名:{t.get('rank','')}"
                      f" | 销售额:{t.get('est_sales_amount','')}"
                      f" | 观众:{t.get('total_viewers','')}")
            if len(all_talents) > 5:
                print(f"  ... 共 {len(all_talents)} 条")

        print(f"\n[done] 共采集 {len(all_talents)} 条，"
              "浏览器保持打开")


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
