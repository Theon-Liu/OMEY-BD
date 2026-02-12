"""导航：登录后进入直播带货榜（内部页面）"""
import asyncio
import random
from playwright.async_api import Page
from .config import (
    YW_RANK_URL, PAGE_LOAD_TIMEOUT_MS,
    DELAY_MIN, DELAY_MAX,
)


async def _human_delay():
    """模拟人工操作的随机延迟"""
    await asyncio.sleep(random.uniform(DELAY_MIN, DELAY_MAX))


async def dismiss_dialogs(page: Page) -> None:
    """关闭友望页面可能出现的弹窗"""
    await page.keyboard.press("Escape")
    await asyncio.sleep(0.5)
    # 关闭 el-dialog 弹窗的关闭按钮
    close_btn = page.locator(
        ".el-dialog__headerbtn:visible")
    count = await close_btn.count()
    for i in range(min(count, 3)):
        try:
            await close_btn.nth(i).click(
                force=True, timeout=2000)
            await asyncio.sleep(0.3)
        except Exception:
            pass


async def switch_rank_type(
        page: Page, rank_type: str) -> int:
    """切换榜单类型（月榜/周榜/日榜）

    按钮组结构：div.el-button-group 内有日榜/周榜/月榜/自定义
    激活状态：el-button--primary
    返回切换后的数据行数，失败返回 0。
    """
    try:
        btn = page.locator(
            f".el-button-group button:has-text('{rank_type}')"
        ).first
        if await btn.count() == 0:
            print(f"[nav] 未找到{rank_type}按钮")
            return 0
        cls = await btn.get_attribute("class") or ""
        if "el-button--primary" in cls:
            print(f"[nav] {rank_type}已是当前选中")
            row_count = await page.locator(
                ".list-row").count()
            return row_count
        await btn.click(timeout=5000)
        print(f"[nav] >>> 切换到【{rank_type}】<<<")
        await asyncio.sleep(3)
        try:
            await page.locator(
                ".list-row").first.wait_for(
                state="attached", timeout=15000)
            row_count = await page.locator(
                ".list-row").count()
            print(f"[nav] {rank_type}数据已加载，"
                  f"{row_count} 行")
            return row_count
        except Exception:
            print(f"[nav] {rank_type}数据加载超时")
            return 0
    except Exception as e:
        print(f"[nav] 切换{rank_type}失败: {e}")
        return 0


async def navigate_to_rank(page: Page) -> bool:
    """导航到内部直播带货榜页面，成功返回 True"""
    try:
        print(f"[nav] 导航到直播带货榜: {YW_RANK_URL}")
        await page.goto(
            YW_RANK_URL, timeout=PAGE_LOAD_TIMEOUT_MS)
        await asyncio.sleep(3)
        await dismiss_dialogs(page)

        # 等待 list-row 数据行加载
        try:
            await page.locator(".list-row").first.wait_for(
                state="attached", timeout=15000)
            row_count = await page.locator(
                ".list-row").count()
            print(f"[nav] 榜单已加载，{row_count} 行数据")
        except Exception:
            print("[nav] 等待榜单加载超时，继续执行...")

        print(f"[nav] 导航完成, URL: {page.url}")
        return True
    except Exception as e:
        print(f"[nav] 导航失败: {e}")
        return False
