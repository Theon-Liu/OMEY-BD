"""导航：登录后进入直播带货榜（内部页面）"""
import asyncio
import random
from playwright.async_api import Page
from .config import (
    YW_RANK_URL, PAGE_LOAD_TIMEOUT_MS,
    DATA_DIR, DELAY_MIN, DELAY_MAX,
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


async def _switch_to_monthly(page: Page) -> None:
    """切换到月榜

    按钮组结构：div.el-button-group 内有日榜/周榜/月榜/自定义
    激活状态：el-button--primary，未激活：el-button--default
    """
    try:
        btn = page.locator(
            ".el-button-group button:has-text('月榜')"
        ).first
        if await btn.count() == 0:
            print("[nav] 未找到月榜按钮，"
                  "使用当前默认榜单")
            return
        cls = await btn.get_attribute("class") or ""
        if "el-button--primary" in cls:
            print("[nav] 月榜已是当前选中，无需切换")
            return
        await btn.click(timeout=5000)
        print("[nav] 已点击月榜按钮")
        await asyncio.sleep(3)
        # 等待数据重新加载
        try:
            await page.locator(
                ".list-row").first.wait_for(
                state="attached", timeout=15000)
            row_count = await page.locator(
                ".list-row").count()
            print(f"[nav] 月榜数据已加载，"
                  f"{row_count} 行")
        except Exception:
            print("[nav] 月榜数据加载超时")
    except Exception as e:
        print(f"[nav] 切换月榜失败: {e}")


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

        # 切换到月榜（BD流程要求查看月榜数据）
        await _switch_to_monthly(page)

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        await page.screenshot(
            path=str(DATA_DIR / "yw_debug_rank.png"),
            timeout=10000)
        print(f"[nav] 导航完成, URL: {page.url}")
        return True
    except Exception as e:
        print(f"[nav] 导航失败: {e}")
        return False
