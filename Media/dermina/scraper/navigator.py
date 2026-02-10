"""SPA 导航：优选联盟 → 达人广场 → 筛选排序"""
import asyncio
import random
from playwright.async_api import Page
from .config import (
    TALENT_SQUARE_URL,
    WX_STORE_BASE,
    PAGE_LOAD_TIMEOUT_MS,
    ACTION_DELAY_SEC,
    DATA_DIR,
    DELAY_MIN,
    DELAY_MAX,
)


async def _human_delay():
    """模拟人工操作的随机延迟"""
    await asyncio.sleep(random.uniform(DELAY_MIN, DELAY_MAX))


async def dismiss_all_dialogs(page: Page) -> None:
    """循环关闭页面上所有弹窗，多策略组合"""
    # 策略1：Playwright locator 点击关闭按钮（穿透 Shadow DOM）
    for attempt in range(8):
        close_btn = page.locator(
            ".weui-desktop-dialog__close-btn:visible"
        )
        count = await close_btn.count()
        if count == 0:
            break
        try:
            await close_btn.first.click(force=True, timeout=3000)
            await asyncio.sleep(0.5)
            print(f"[nav] 关闭弹窗 #{attempt + 1}")
        except Exception:
            await page.keyboard.press("Escape")
            await asyncio.sleep(0.5)

    # 策略2：JS 点击所有关闭按钮（覆盖更多弹窗类型）
    clicked = await page.evaluate("""() => {
        let count = 0;
        const sels = [
            '.weui-desktop-dialog__close-btn',
            '[class*="dialog"] [class*="close"]',
            '[class*="modal"] [class*="close"]',
            '[class*="popup"] [class*="close"]',
        ];
        for (const sel of sels) {
            document.querySelectorAll(sel).forEach(btn => {
                try { btn.click(); count++; } catch(e) {}
            });
        }
        return count;
    }""")
    if clicked > 0:
        print(f"[nav] JS 点击了 {clicked} 个关闭按钮")
        await asyncio.sleep(1)

    # 策略3：Escape 键
    await page.keyboard.press("Escape")
    await asyncio.sleep(0.5)

    # 策略4：CSS 隐藏 + DOM 移除（终极兜底）
    await _force_remove_dialog(page)
    print("[nav] 弹窗清理完成")


async def _force_remove_dialog(page: Page) -> None:
    """注入 CSS 隐藏所有弹窗 + JS 移除弹窗 DOM"""
    await page.evaluate("""() => {
        if (document.getElementById('__dialog_killer')) return;
        const style = document.createElement('style');
        style.id = '__dialog_killer';
        style.textContent = `
            .weui-desktop-dialog,
            .weui-desktop-dialog__wrp,
            .weui-desktop-dialog__mask,
            .v-transfer-dom,
            .specail_msg_dialog,
            .in_page_logn_popup,
            .feedback-form-modal,
            [class*="dialog__mask"],
            [class*="dialog__wrp"] {
                display: none !important;
                pointer-events: none !important;
                visibility: hidden !important;
                z-index: -9999 !important;
            }
        `;
        document.head.appendChild(style);
    }""")
    removed = await page.evaluate("""() => {
        const sels = [
            '.v-transfer-dom',
            '.weui-desktop-dialog__wrp',
            '.weui-desktop-dialog__mask',
            '.specail_msg_dialog',
            '.in_page_logn_popup',
            '.feedback-form-modal',
        ];
        let count = 0;
        for (const sel of sels) {
            document.querySelectorAll(sel).forEach(el => {
                el.remove(); count++;
            });
        }
        return count;
    }""")
    if removed > 0:
        print(f"[nav] 移除了 {removed} 个弹窗 DOM 节点")
    await asyncio.sleep(0.3)


async def navigate_to_talent_square(page: Page) -> bool:
    """导航到优选联盟-达人广场页面，成功返回 True"""
    try:
        print("[nav] URL 直达达人广场...")
        await page.goto(TALENT_SQUARE_URL, timeout=PAGE_LOAD_TIMEOUT_MS)
        await asyncio.sleep(2)

        # 先清弹窗，再等内容
        await dismiss_all_dialogs(page)

        # 等待 table 出现（Playwright locator 穿透 Shadow DOM）
        try:
            await page.locator("table tbody tr").first.wait_for(
                state="attached", timeout=30000
            )
            rows = await page.locator("table tbody tr").count()
            print(f"[nav] 内容已加载, {rows} 行")
        except Exception:
            print("[nav] 等待内容加载超时，继续执行...")

        print(f"[nav] 导航完成, URL: {page.url}")
        # 再清一次弹窗（可能导航后又弹出新的）
        await dismiss_all_dialogs(page)
        try:
            await page.screenshot(
                path=str(DATA_DIR / "debug_nav.png"),
                timeout=10000)
        except Exception:
            pass  # 截图失败不影响流程
        return True
    except Exception as e:
        print(f"[nav] URL 直达失败: {e}")
        return False


async def apply_filters(page: Page) -> None:
    """选择"美妆护肤"类目 + 按"带货销售额"降序排序"""
    print("[nav] 应用筛选条件...")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    await dismiss_all_dialogs(page)

    # 1. 选择类目（定位筛选面板中的复选框，而非卡片中的标签）
    try:
        beauty = page.locator(
            ".weui-desktop-form__check-content",
        ).get_by_text("美妆护肤", exact=True)
        if await beauty.count() > 0:
            await beauty.first.click(force=True, timeout=10000)
            await _human_delay()
            # 等待筛选结果刷新
            await asyncio.sleep(3)
            print("[nav] 已选择类目: 美妆护肤")
        else:
            print("[nav] 未找到筛选面板中的'美妆护肤'")
    except Exception as e:
        print(f"[nav] 类目筛选失败: {e}")

    await _human_delay()

    # 2. 勾选"有联系方式"（其他筛选行）
    try:
        has_contact = page.locator(
            ".weui-desktop-form__check-content",
        ).get_by_text("有联系方式", exact=True)
        if await has_contact.count() > 0:
            await has_contact.first.click(force=True, timeout=10000)
            await _human_delay()
            await asyncio.sleep(3)
            print("[nav] 已勾选: 有联系方式")
        else:
            print("[nav] 未找到'有联系方式'筛选项")
    except Exception as e:
        print(f"[nav] '有联系方式'筛选失败: {e}")

    await _human_delay()

    # 3. 按"带货销售额"排序（点击表头 th）
    try:
        sales_th = page.locator("th").get_by_text(
            "带货销售额", exact=False)
        if await sales_th.count() > 0:
            await sales_th.first.click(force=True)
            print("[nav] 点击'带货销售额'表头排序（第1次）")
            await asyncio.sleep(3)
            await _human_delay()
            # 重新获取再点第2次确保降序
            sales_th2 = page.locator("th").get_by_text(
                "带货销售额", exact=False)
            if await sales_th2.count() > 0:
                await sales_th2.first.click(force=True)
                print("[nav] 点击'带货销售额'表头排序（第2次）")
                await asyncio.sleep(3)
        else:
            print("[nav] 未找到'带货销售额'表头")
    except Exception as e:
        print(f"[nav] 排序失败: {e}")

    # 等待排序后数据刷新
    await asyncio.sleep(3)
    try:
        await page.screenshot(
            path=str(DATA_DIR / "debug_after_filter.png"),
            timeout=10000)
    except Exception:
        pass
    print("[nav] 筛选+排序完成")
