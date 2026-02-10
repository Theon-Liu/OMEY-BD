"""达人信息提取：列表页 + 详情页 + 翻页"""
import asyncio
import random
import re
from datetime import datetime
from playwright.async_api import Page
from .config import ACTION_DELAY_SEC, DATA_DIR, DELAY_MIN, DELAY_MAX


async def _human_delay(multiplier=1.0):
    """模拟人工操作的随机延迟"""
    await asyncio.sleep(
        random.uniform(DELAY_MIN, DELAY_MAX) * multiplier
    )


async def extract_talent_list(page: Page) -> list[dict]:
    """提取当前页所有达人基本信息"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 等待页面内容加载
    await asyncio.sleep(3)
    # 向下滚动加载更多达人
    await page.evaluate("window.scrollBy(0, 500)")
    await asyncio.sleep(2)
    try:
        await page.screenshot(
            path=str(DATA_DIR / "debug_list.png"),
            full_page=False, timeout=10000)
    except Exception:
        pass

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
            "phone": "",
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


async def get_contact_info(page: Page, card) -> dict:
    """BD 流程步骤 6-9：点详情→联系→确认→提取微信号和手机号

    点击"详情"会打开新 tab，在新 tab 上操作后关闭。
    如果"联系"按钮灰色/禁用，跳过该达人。
    """
    result = {"contact": "", "phone": ""}
    detail_page = None
    try:
        # 先滚动到该行使其可见
        try:
            await card.scroll_into_view_if_needed(timeout=5000)
            await asyncio.sleep(0.5)
        except Exception:
            pass

        # 步骤6：点击"详情"，捕获新 tab
        detail_btn = card.get_by_text("详情", exact=True)
        async with page.context.expect_page(timeout=15000) as new_page:
            if await detail_btn.count() > 0:
                await detail_btn.first.click(force=True, timeout=10000)
            else:
                await card.click(timeout=10000)
        detail_page = await new_page.value
        await detail_page.wait_for_load_state("domcontentloaded")
        # 模拟人工浏览详情页，避免频率限制
        await _human_delay(multiplier=2.0)

        # 在详情页上操作
        result = await _extract_from_detail(detail_page)
    except Exception as e:
        print(f"[extract] 获取联系方式失败: {e}")
    finally:
        # 关闭详情页 tab，回到列表页
        if detail_page and not detail_page.is_closed():
            await detail_page.close()
        # 关闭后等待，避免频率限制
        await asyncio.sleep(random.uniform(1.0, 2.0))
    return result


async def _extract_from_detail(detail_page: Page) -> dict:
    """在详情页 tab 上：点击联系按钮 → 等待 popover → 提取微信号/手机号"""
    result = {"contact": "", "phone": ""}

    # 截图详情页（仅首次）
    debug_path = DATA_DIR / "debug_contact.png"
    if not debug_path.exists():
        try:
            await detail_page.screenshot(
                path=str(debug_path), timeout=10000)
        except Exception:
            pass

    # 找"联系"按钮
    contact_btn = detail_page.get_by_text("联系", exact=True)
    if await contact_btn.count() == 0:
        print("[extract] 未找到联系按钮，跳过")
        return result

    btn_el = contact_btn.first
    is_disabled = await btn_el.is_disabled()
    cls = await btn_el.get_attribute("class") or ""
    if is_disabled or "disabled" in cls or "grey" in cls:
        print("[extract] 联系按钮禁用，跳过")
        return result

    # 不用 force=True，让 Playwright 真正模拟点击以触发 popover
    # 先滚动到按钮位置
    try:
        await btn_el.scroll_into_view_if_needed(timeout=5000)
        await asyncio.sleep(0.5)
    except Exception:
        pass
    try:
        await btn_el.click(timeout=10000)
    except Exception:
        # 回退：如果普通点击被遮挡，用 force
        await btn_el.click(force=True)
    await _human_delay(multiplier=1.5)

    # 等待 popover 出现（含"可通过"关键文本）
    result = await _extract_from_popover(detail_page)
    return result


async def _extract_from_popover(page: Page) -> dict:
    """从联系按钮弹出的 popover 中提取微信号和手机号

    popover 结构（来自用户截图）：
      "可通过微信或电话联系带货者"
      微信图标 + 微信号 + 复制按钮
      电话图标 + 手机号 + 复制按钮
    """
    result = {"contact": "", "phone": ""}

    # 等待 popover 出现
    try:
        popover_marker = page.get_by_text("可通过", exact=False)
        await popover_marker.first.wait_for(
            state="visible", timeout=8000)
    except Exception:
        print("[extract] popover 未弹出")
        return result

    # 找到包含联系方式的 popover 容器
    # 策略1：从 [class*='contact']:visible 获取文本
    contact_el = page.locator("[class*='contact']:visible")
    popover_text = ""
    if await contact_el.count() > 0:
        popover_text = await contact_el.first.inner_text()

    # 策略2：从 popover 可见元素获取
    if not popover_text:
        popover_el = page.locator(
            "[class*='popover']:visible:has-text('可通过')")
        if await popover_el.count() > 0:
            popover_text = await popover_el.first.inner_text()

    # 策略3：从 popover_marker 的父级获取
    if not popover_text:
        popover_text = await popover_marker.first.inner_text()

    if not popover_text:
        print("[extract] popover 文本为空")
        return result

    lines = [l.strip() for l in popover_text.split("\n")
             if l.strip()]

    # 提取手机号（11位）
    for line in lines:
        phone_m = re.search(r"1[3-9]\d{9}", line)
        if phone_m:
            result["phone"] = phone_m.group()
            break

    # 提取微信号：排除已知非微信号的文本
    skip_words = {"联系", "复制", "可通过", "带货者", "微信",
                  "电话", "或", "手机"}
    for line in lines:
        if line in skip_words or len(line) < 4:
            continue
        if re.fullmatch(r"1[3-9]\d{9}", line):
            continue  # 这是手机号，不是微信号
        # 微信号通常是字母数字下划线组合，4-20位
        if re.fullmatch(r"[a-zA-Z0-9_-]{4,20}", line):
            result["contact"] = line
            break

    if result["contact"] or result["phone"]:
        print(f"[extract] 微信={result['contact']}"
              f" 手机={result['phone']}")
    else:
        print(f"[extract] 未提取到联系方式, "
              f"popover文本: {popover_text[:150]}")
    return result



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
