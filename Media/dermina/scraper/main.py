"""主入口：串联全流程"""
import sys
import asyncio
import argparse
from playwright.async_api import async_playwright
from .config import (
    WX_STORE_LOGIN,
    HEADLESS,
    VIEWPORT,
    PAGE_LOAD_TIMEOUT_MS,
    DATA_DIR,
    DEFAULT_PAGES,
)
from .cookie_manager import load_cookies, ensure_login
from .navigator import navigate_to_talent_square, apply_filters
from .extractor import extract_talent_list, get_contact_info, go_next_page


def parse_args():
    parser = argparse.ArgumentParser(description="微信小店达人采集")
    parser.add_argument("--headless", action="store_true", help="无头模式")
    parser.add_argument("--skip-feishu", action="store_true", help="跳过飞书写入")
    parser.add_argument("--pages", type=int, default=DEFAULT_PAGES, help="采集页数")
    parser.add_argument("--no-contact", action="store_true", help="跳过联系方式采集")
    return parser.parse_args()


async def run(args):
    """主流程"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    headless = args.headless or HEADLESS
    all_talents = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context(viewport=VIEWPORT)
        page = await context.new_page()
        page.set_default_timeout(PAGE_LOAD_TIMEOUT_MS)

        # 1. 登录
        print("=" * 40)
        print("步骤 1/4: 登录微信小店")
        print("=" * 40)
        has_cookie = await load_cookies(context)
        await page.goto(WX_STORE_LOGIN, timeout=PAGE_LOAD_TIMEOUT_MS)
        await ensure_login(page, context)

        # 2. 导航到达人广场
        print("=" * 40)
        print("步骤 2/4: 导航到达人广场")
        print("=" * 40)
        ok = await navigate_to_talent_square(page)
        if not ok:
            print("[error] 导航失败，请检查截图")
            print("[info] 浏览器保持打开，按 Enter 关闭...")
            try:
                await asyncio.get_event_loop().run_in_executor(
                    None, input)
            except EOFError:
                await asyncio.sleep(300)
            await browser.close()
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

            if not args.no_contact:
                pass

            all_talents.extend(talents)

            if pg < args.pages - 1:
                has_next = await go_next_page(page)
                if not has_next:
                    print("[info] 没有更多页了")
                    break

        # 不自动关闭浏览器，等待用户确认
        print(f"\n共采集 {len(all_talents)} 条达人信息")
        print("[info] 浏览器保持打开，按 Enter 关闭...")
        try:
            await asyncio.get_event_loop().run_in_executor(
                None, input)
        except EOFError:
            # 非交互模式下等待 5 分钟后自动关闭
            print("[info] 非交互模式，300秒后自动关闭...")
            await asyncio.sleep(300)
        await browser.close()

    # 5. 写入飞书
    if not args.skip_feishu and all_talents:
        print("=" * 40)
        print("步骤 4/4: 写入飞书多维表格")
        print("=" * 40)
        from .feishu_writer import write_talents
        write_talents(all_talents)
    elif args.skip_feishu:
        print("[info] 已跳过飞书写入")
        # 输出采集结果预览
        for i, t in enumerate(all_talents[:5]):
            print(f"  {i+1}. {t.get('name', '?')} | {t.get('fans', '')} | {t.get('sales', '')}")
        if len(all_talents) > 5:
            print(f"  ... 共 {len(all_talents)} 条")


def main():
    args = parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
