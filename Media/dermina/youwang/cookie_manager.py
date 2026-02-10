"""Cookie 管理：保存/加载/自动登录（手机号+密码）"""
import json
import asyncio
from playwright.async_api import BrowserContext, Page
from .config import (
    COOKIE_FILE, DATA_DIR, LOGIN_TIMEOUT_SEC,
    YW_LOGIN_URL, YW_PHONE, YW_PASSWORD,
)


async def load_cookies(context: BrowserContext) -> bool:
    """从 JSON 文件加载 cookie，成功返回 True"""
    if not COOKIE_FILE.exists():
        return False
    try:
        cookies = json.loads(COOKIE_FILE.read_text(encoding="utf-8"))
        if not cookies:
            return False
        await context.add_cookies(cookies)
        print(f"[cookie] 已加载 {len(cookies)} 条 cookie")
        return True
    except (json.JSONDecodeError, Exception) as e:
        print(f"[cookie] 加载失败: {e}")
        return False


async def save_cookies(context: BrowserContext) -> None:
    """导出浏览器 cookie 到 JSON 文件"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    cookies = await context.cookies()
    COOKIE_FILE.write_text(
        json.dumps(cookies, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[cookie] 已保存 {len(cookies)} 条 cookie")


async def is_logged_in(page: Page) -> bool:
    """检测友望页面是否已登录

    已登录特征（实测）：
    - 页面有"工作台"、"购买续费"、"我的订阅"等导航文本
    - 没有可见的登录按钮（导航右侧显示"立即体验"而非"登录"）
    """
    await page.wait_for_load_state("domcontentloaded")
    await asyncio.sleep(2)
    try:
        text = await page.inner_text("body")
    except Exception:
        return False
    # 已登录标志关键词（实测页面中出现）
    logged_in_keywords = ["工作台", "购买续费", "我的订阅", "数据导出管理"]
    for kw in logged_in_keywords:
        if kw in text:
            print(f"[login] 检测到已登录标志: '{kw}'")
            return True
    return False


async def ensure_login(page: Page, context: BrowserContext) -> None:
    """确保已登录友望数据

    友望登录是主站弹窗，流程：
    1. 访问主站 → 点击"登录"按钮 → 弹出登录弹窗
    2. 切换到"账号登录"tab → 填写手机号+密码 → 点击登录
    """
    if await is_logged_in(page):
        print("[login] 已登录友望数据")
        await save_cookies(context)
        return

    print("[login] 未登录，开始自动登录...")
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 确保在友望主站
    if "youwant.cn" not in page.url:
        await page.goto(YW_LOGIN_URL, timeout=30000)
        await asyncio.sleep(3)

    await page.screenshot(
        path=str(DATA_DIR / "yw_debug_before_login.png"))

    # 点击页面上的"登录"按钮，触发登录弹窗
    await _click_login_trigger(page)
    await asyncio.sleep(2)
    await page.screenshot(
        path=str(DATA_DIR / "yw_debug_login_popup.png"))

    # 切换到"账号登录"（密码登录）模式
    await _switch_to_password_login(page)

    # 填写手机号（只操作可见的 input）
    await _fill_phone(page)
    await asyncio.sleep(0.5)

    # 填写密码
    await _fill_password(page)
    await asyncio.sleep(0.5)

    # 勾选同意协议
    await _check_agreement(page)
    await asyncio.sleep(0.3)

    # 点击登录提交按钮
    await _click_submit(page)
    await asyncio.sleep(3)
    await page.screenshot(
        path=str(DATA_DIR / "yw_debug_after_submit.png"))

    # 检查是否有错误提示
    try:
        body_text = await page.inner_text("body")
        error_keywords = ["密码错误", "账号错误", "验证码",
                          "频繁", "失败", "错误"]
        for kw in error_keywords:
            if kw in body_text:
                print(f"[login] 检测到错误提示: {kw}")
                break
    except Exception:
        pass

    # 等待登录完成
    for i in range(LOGIN_TIMEOUT_SEC // 2):
        await asyncio.sleep(2)
        if await is_logged_in(page):
            print("[login] 登录成功")
            await save_cookies(context)
            return
        if i % 10 == 0 and i > 0:
            print(f"  [{i*2}s] 等待登录完成...")
            await page.screenshot(
                path=str(DATA_DIR / "yw_debug_login_wait.png"))

    raise TimeoutError(
        f"友望登录超时({LOGIN_TIMEOUT_SEC}s)，"
        "请检查 data/yw_debug_login_popup.png"
    )


async def _click_login_trigger(page: Page) -> None:
    """点击页面上的登录入口按钮

    优先用精确文本匹配，避免 [class*='login'] 误匹配。
    点击后验证弹窗是否打开（检查可见的 input 或 dialog）。
    """
    # 精确文本选择器优先
    selectors = [
        "a:has-text('登录'):visible",
        "button:has-text('登录'):visible",
        "text=登录/注册",
    ]
    for sel in selectors:
        btn = page.locator(sel)
        count = await btn.count()
        if count > 0:
            try:
                await btn.first.click(timeout=5000)
                print(f"[login] 已点击登录入口 ({sel})")
                await asyncio.sleep(2)
                if await _verify_login_popup(page):
                    return
                print("[login] 弹窗未打开，尝试下一个选择器")
            except Exception:
                continue
    # 回退：JS 精确匹配文本
    clicked = await page.evaluate("""() => {
        const els = document.querySelectorAll('a, button, span');
        for (const el of els) {
            const t = el.textContent.trim();
            if ((t === '登录' || t === '登录/注册')
                && el.offsetParent !== null) {
                el.click();
                return true;
            }
        }
        return false;
    }""")
    if clicked:
        print("[login] JS 点击了登录入口")
    else:
        print("[login] 未找到登录入口按钮")


async def _verify_login_popup(page: Page) -> bool:
    """验证登录弹窗是否已打开"""
    # 检查是否有可见的密码输入框或手机号输入框
    checks = [
        "input[type='password']:visible",
        "input[placeholder*='手机']:visible",
        "input[placeholder*='密码']:visible",
    ]
    for sel in checks:
        if await page.locator(sel).count() > 0:
            return True
    # 检查是否有含"账号登录"/"密码登录"的可见文本
    for text in ["账号登录", "密码登录", "验证码登录"]:
        if await page.get_by_text(text).count() > 0:
            return True
    return False


async def _switch_to_password_login(page: Page) -> None:
    """切换到账号密码登录模式"""
    tabs = ["账号登录", "密码登录", "账号密码"]
    for text in tabs:
        tab = page.get_by_text(text, exact=False)
        if await tab.count() > 0:
            try:
                await tab.first.click(timeout=3000)
                print(f"[login] 已切换到: {text}")
                await asyncio.sleep(1)
                return
            except Exception:
                continue
    print("[login] 未找到密码登录 tab，可能已在密码模式")


async def _fill_phone(page: Page) -> None:
    """填写手机号（只操作可见的 input）"""
    # 优先找可见的手机号输入框
    phone = page.locator(
        "input[placeholder*='手机']:visible, "
        "input[name='tel']:visible"
    )
    if await phone.count() > 0:
        await phone.first.fill(YW_PHONE)
        print(f"[login] 已填写手机号: {YW_PHONE[:3]}****")
        return
    # 回退：可见 input 中的第一个
    inputs = page.locator("input:visible")
    if await inputs.count() > 0:
        await inputs.first.fill(YW_PHONE)
        print(f"[login] 已填写手机号(回退): {YW_PHONE[:3]}****")


async def _fill_password(page: Page) -> None:
    """填写密码"""
    pwd = page.locator(
        "input[type='password']:visible, "
        "input[placeholder*='密码']:visible"
    )
    if await pwd.count() > 0:
        await pwd.first.fill(YW_PASSWORD)
        print("[login] 已填写密码")
        return
    inputs = page.locator("input:visible")
    count = await inputs.count()
    if count >= 2:
        await inputs.nth(1).fill(YW_PASSWORD)
        print("[login] 已填写密码(回退)")


async def _click_submit(page: Page) -> None:
    """点击登录提交按钮"""
    selectors = [
        "button:has-text('登录'):visible",
        "input[type='submit']:visible",
        "[class*='login-btn']:visible",
        "[class*='submit']:visible",
    ]
    for sel in selectors:
        btn = page.locator(sel)
        if await btn.count() > 0:
            try:
                await btn.first.click(timeout=5000)
                print(f"[login] 已点击提交按钮 ({sel})")
                return
            except Exception:
                continue
    print("[login] 未找到提交按钮")


async def _check_agreement(page: Page) -> None:
    """勾选同意协议 checkbox"""
    selectors = [
        "input[type='checkbox']:visible",
        "[class*='agree']:visible",
        "[class*='check']:visible",
        "[class*='protocol'] input:visible",
    ]
    for sel in selectors:
        cb = page.locator(sel)
        if await cb.count() > 0:
            try:
                checked = await cb.first.is_checked()
                if not checked:
                    await cb.first.click(force=True, timeout=3000)
                    print("[login] 已勾选同意协议")
                else:
                    print("[login] 协议已勾选")
                return
            except Exception:
                continue
    # 回退：JS 点击 checkbox
    clicked = await page.evaluate("""() => {
        const cbs = document.querySelectorAll(
            'input[type="checkbox"]');
        for (const cb of cbs) {
            if (!cb.checked) { cb.click(); return true; }
        }
        return false;
    }""")
    if clicked:
        print("[login] JS 勾选了协议")
    else:
        print("[login] 未找到协议 checkbox")

