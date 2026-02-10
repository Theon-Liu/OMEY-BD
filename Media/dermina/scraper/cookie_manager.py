"""Cookie 管理：保存/加载/登录等待"""
import json
import asyncio
from playwright.async_api import BrowserContext, Page
from .config import COOKIE_FILE, DATA_DIR, LOGIN_TIMEOUT_SEC


async def load_cookies(context: BrowserContext) -> bool:
    """从 JSON 文件加载 cookie 到浏览器，成功返回 True。
    如果 biz_ticket 为空则视为无效 cookie。
    """
    if not COOKIE_FILE.exists():
        return False
    try:
        cookies = json.loads(COOKIE_FILE.read_text(encoding="utf-8"))
        # 检查关键 cookie 是否有效
        ticket = next(
            (c for c in cookies if c["name"] == "biz_ticket"), None
        )
        if ticket and not ticket.get("value"):
            print("[cookie] biz_ticket 为空，cookie 已失效")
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
    """检测当前页面是否已进入后台（有左侧菜单如商品管理等）"""
    await page.wait_for_load_state("domcontentloaded")
    await asyncio.sleep(2)
    text = await page.inner_text("body")
    backend_keywords = ["商品管理", "订单", "店铺管理", "优选联盟", "营销中心"]
    return any(kw in text for kw in backend_keywords)


async def ensure_login(page: Page, context: BrowserContext) -> None:
    """确保已登录并进入后台，全程轮询页面内容判断状态"""
    if await is_logged_in(page):
        print("[login] 已登录（后台）")
        await save_cookies(context)
        return

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    await page.screenshot(path=str(DATA_DIR / "debug_qrcode.png"))
    print(f"[login] 请在 {LOGIN_TIMEOUT_SEC} 秒内用微信扫码登录...")
    print("[login] 二维码截图: data/debug_qrcode.png")

    # 统一轮询：等待进入后台（不管中间经过几个页面）
    for i in range(LOGIN_TIMEOUT_SEC // 2):
        await asyncio.sleep(2)
        try:
            text = await page.inner_text("body")
        except Exception:
            continue
        # 已进入后台
        if any(kw in text for kw in ["商品管理", "优选联盟", "营销中心"]):
            print("[login] 已进入后台")
            break
        if i % 10 == 0:
            url = page.url
            print(f"  [{i*2}s] 等待中... URL: {url[:80]}")
    else:
        # 第一轮超时，再等一轮（不关浏览器）
        await page.screenshot(path=str(DATA_DIR / "debug_login_fail.png"))
        print("[login] 首轮等待超时，再等 180 秒...")
        for i in range(90):
            await asyncio.sleep(2)
            try:
                text = await page.inner_text("body")
            except Exception:
                continue
            if any(kw in text for kw in [
                "商品管理", "优选联盟", "营销中心"
            ]):
                print("[login] 已进入后台（第二轮）")
                break
            if i % 10 == 0:
                print(f"  [+{i*2}s] 继续等待...")
        else:
            raise TimeoutError(
                "登录超时(360s)，请检查 debug_login_fail.png"
            )

    await asyncio.sleep(3)
    await save_cookies(context)
    print("[login] 登录完成")
