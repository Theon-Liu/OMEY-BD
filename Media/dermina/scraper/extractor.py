"""达人信息提取：列表页 + 详情页 + 翻页"""
import asyncio
from datetime import datetime
from playwright.async_api import Page
from .config import ACTION_DELAY_SEC, DATA_DIR


async def extract_talent_list(page: Page) -> list[dict]:
    """提取当前页所有达人基本信息"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 等待页面内容加载
    await asyncio.sleep(3)
    # 向下滚动加载更多达人
    await page.evaluate("window.scrollBy(0, 500)")
    await asyncio.sleep(2)
    await page.screenshot(
        path=str(DATA_DIR / "debug_list.png"), full_page=True
    )

    # 始终导出 DOM 结构用于调试
    await _dump_page_structure(page)

    talents = []
    # 达人广场是表格布局，尝试表格行选择器
    card_selectors = [
        "table tbody tr",
        "[class*='finder-table'] tr",
        "[class*='table'] tbody tr",
        "[class*='list-item']",
        "[class*='finder-card']",
        "[class*='creator-item']",
        "[class*='anchor-item']",
    ]

    cards = None
    for sel in card_selectors:
        locator = page.locator(sel)
        count = await locator.count()
        print(f"[extract] 尝试 '{sel}' → {count} 个")
        if 3 <= count <= 100:
            cards = locator
            print(f"[extract] [ok] 选择器 '{sel}' 匹配 {count} 个元素")
            break

    if not cards:
        # 回退：用 JS 探测含达人昵称的行级元素
        cards = await _find_rows_by_js(page)
        if not cards:
            print("[extract] 未找到达人列表，请检查 debug 文件")
            return talents

    count = await cards.count()
    for i in range(count):
        card = cards.nth(i)
        info = await _parse_card(card, i)
        if info:
            talents.append(info)

    print(f"[extract] 当前页提取 {len(talents)} 条达人信息")
    return talents


async def _find_rows_by_js(page: Page):
    """用 JS 探测达人行级元素，返回 locator 或 None"""
    # 找到包含"达人昵称"表头的表格，取其行
    js = """() => {
        // 策略1：找表格
        const tables = document.querySelectorAll('table');
        for (const t of tables) {
            const rows = t.querySelectorAll('tbody tr');
            if (rows.length >= 3) return 'table tbody tr';
        }
        // 策略2：找含"邀约"按钮的行的共同父级
        const btns = document.querySelectorAll('button');
        const inviteBtns = [...btns].filter(
            b => b.textContent.includes('邀约'));
        if (inviteBtns.length >= 3) {
            const row = inviteBtns[0].closest('[class]');
            if (row && row.className) {
                const cls = row.className.split(' ')[0];
                const sel = '.' + cls;
                const count = document.querySelectorAll(sel).length;
                if (count >= 3 && count <= 100) return sel;
            }
        }
        // 策略3：找含头像 img 的重复容器
        const imgs = document.querySelectorAll('img[src*="avatar"], img[src*="head"]');
        if (imgs.length >= 3) {
            const parent = imgs[0].closest('[class]');
            if (parent) {
                const cls = parent.className.split(' ')[0];
                return '.' + cls;
            }
        }
        return null;
    }"""
    sel = await page.evaluate(js)
    if sel:
        locator = page.locator(sel)
        count = await locator.count()
        print(f"[extract] JS 探测到选择器 '{sel}' → {count} 个")
        if 3 <= count <= 100:
            return locator
    print("[extract] JS 探测未找到合适选择器")
    return None


async def _parse_card(card, index: int) -> dict | None:
    """解析单个达人卡片的基本信息

    已知行结构（每行 \n 分隔）：
    名称 | 类目 | 评分: X.XX | 粉丝数 | 销售额1 | 销售额2 | 销售额3 | 数字 | 详情
    """
    try:
        text = await card.inner_text()
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        if not lines:
            return None

        info = {
            "name": lines[0] if lines else "",
            "raw_text": text[:300],
            "fans": "",
            "sales": "",
            "category": "",
            "score": "",
            "contact": "",
            "collect_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "source": "微信小店优选联盟",
        }

        for line in lines[1:]:
            if "评分" in line:
                info["score"] = line.replace("评分:", "").replace("评分：", "").strip()
            elif line.startswith("￥") or "万" in line:
                if not info["fans"]:
                    info["fans"] = line
                elif not info["sales"]:
                    info["sales"] = line
            elif any(kw in line for kw in [
                "护肤", "美容", "美妆", "服饰", "食品",
                "运动", "图书", "家居", "数码", "母婴",
            ]):
                info["category"] = line

        return info
    except Exception as e:
        print(f"[extract] 解析卡片 {index} 失败: {e}")
        return None


async def _dump_page_structure(page: Page) -> None:
    """导出页面 DOM 结构用于调试选择器"""
    js = """() => {
        const els = document.querySelectorAll('*');
        const classes = new Set();
        els.forEach(el => {
            if (el.className && typeof el.className === 'string') {
                el.className.split(' ').forEach(c => {
                    if (c.length > 2) classes.add(c);
                });
            }
        });
        return Array.from(classes).sort().join('\\n');
    }"""
    class_list = await page.evaluate(js)
    out = DATA_DIR / "debug_classes.txt"
    out.write_text(class_list, encoding="utf-8")
    print(f"[extract] CSS class 列表已保存到 {out}")

    # 保存含"邀约"按钮附近的行级 HTML（达人行特征）
    html_js = """() => {
        const nodes = [];
        // 找"邀约"按钮的祖先行
        const btns = [...document.querySelectorAll('button')];
        const inviteBtns = btns.filter(
            b => b.textContent.includes('邀约'));
        for (const btn of inviteBtns.slice(0, 3)) {
            let el = btn;
            for (let i = 0; i < 6 && el; i++) el = el.parentElement;
            if (el) nodes.push(el.outerHTML.substring(0, 2000));
        }
        if (nodes.length === 0) {
            // 回退：找含"达人昵称"文本附近的 HTML
            const walker = document.createTreeWalker(
                document.body, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
                const t = walker.currentNode.textContent;
                if (t.includes('达人昵称') || t.includes('销售额')) {
                    let el = walker.currentNode.parentElement;
                    for (let i = 0; i < 5 && el; i++) el = el.parentElement;
                    if (el) nodes.push(el.outerHTML.substring(0, 2000));
                    break;
                }
            }
        }
        return nodes.join('\\n---SEPARATOR---\\n');
    }"""
    html = await page.evaluate(html_js)
    out2 = DATA_DIR / "debug_card_html.txt"
    out2.write_text(html, encoding="utf-8")
    print(f"[extract] 达人卡片 HTML 样本已保存到 {out2}")


async def get_contact_info(page: Page, card) -> str:
    """点击达人卡片进入详情页，提取联系方式后返回"""
    try:
        await card.click()
        await asyncio.sleep(ACTION_DELAY_SEC)

        # 截图详情页（仅首次）
        debug_path = DATA_DIR / "debug_contact.png"
        if not debug_path.exists():
            await page.screenshot(path=str(debug_path))

        # 尝试查找联系方式相关元素
        contact_selectors = [
            "text=微信号",
            "text=联系方式",
            "text=微信",
            "[class*='contact']",
            "[class*='wechat']",
        ]
        contact = ""
        for sel in contact_selectors:
            loc = page.locator(sel)
            if await loc.count() > 0:
                text = await loc.first.inner_text()
                contact = text.strip()
                break

        # 返回列表页（点击返回或浏览器后退）
        back_btn = page.get_by_text("返回", exact=False)
        if await back_btn.count() > 0:
            await back_btn.first.click()
        else:
            await page.go_back()
        await asyncio.sleep(ACTION_DELAY_SEC)

        return contact
    except Exception as e:
        print(f"[extract] 获取联系方式失败: {e}")
        try:
            await page.go_back()
            await asyncio.sleep(ACTION_DELAY_SEC)
        except Exception:
            pass
        return ""


async def go_next_page(page: Page) -> bool:
    """翻到下一页，成功返回 True"""
    try:
        # 尝试多种翻页按钮
        next_selectors = [
            "text=下一页",
            ".next-page",
            "[class*='next']",
            "button:has-text('>')",
            ".pagination .next",
        ]
        for sel in next_selectors:
            btn = page.locator(sel)
            if await btn.count() > 0:
                # 检查是否禁用
                is_disabled = await btn.first.is_disabled()
                if not is_disabled:
                    await btn.first.click()
                    await asyncio.sleep(ACTION_DELAY_SEC * 2)
                    print("[extract] 已翻到下一页")
                    return True
                else:
                    print("[extract] 已到最后一页")
                    return False

        print("[extract] 未找到翻页按钮")
        return False
    except Exception as e:
        print(f"[extract] 翻页失败: {e}")
        return False
