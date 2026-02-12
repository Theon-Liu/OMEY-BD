"""达人信息提取：榜单列表 + 详情页联系方式 + 翻页

内部直播带货榜 DOM 结构（实测）：
- 数据行: div.list-row（每行 8 个 div.col-cell）
- 列顺序: 排名 | 主播信息 | 带货直播(场次) | 观众总数 | 场均观看 | 预估销量 | 预估销售额 | 操作
- 排名: span.num.rank
- 主播名: div.custom-user-name-wrapper 内文本
- 详情按钮: div.curp.orange.option-btns
- 分页: el-pagination（如果有）
"""
import asyncio
import random
from datetime import datetime
from playwright.async_api import Page
from .config import DELAY_MIN, DELAY_MAX


async def _human_delay(multiplier=1.0):
    await asyncio.sleep(
        random.uniform(DELAY_MIN, DELAY_MAX) * multiplier)


async def extract_talent_list(page: Page) -> list[dict]:
    """提取当前页榜单中所有达人基本信息"""
    await asyncio.sleep(2)

    rows = page.locator(".list-row")
    count = await rows.count()
    print(f"[extract] 找到 {count} 行数据")

    if count == 0:
        return []

    talents = []
    for i in range(count):
        row = rows.nth(i)
        info = await _parse_row(row, i)
        if info:
            talents.append(info)

    print(f"[extract] 当前页提取 {len(talents)} 条达人信息")
    return talents


async def _parse_row(row, index: int) -> dict | None:
    """解析 .list-row 中的达人信息

    每行 8 个 .col-cell:
    [0]排名 [1]主播信息 [2]带货直播 [3]观众总数
    [4]场均观看 [5]预估销量 [6]预估销售额 [7]操作
    """
    try:
        cells = row.locator(".col-cell")
        cell_count = await cells.count()
        if cell_count < 7:
            return None

        cell_texts = []
        for j in range(cell_count):
            t = (await cells.nth(j).inner_text()).strip()
            cell_texts.append(t)

        # 排名
        rank = cell_texts[0].strip()

        # 主播名称（cell[1] 可能包含多行：名称、认证信息等）
        name_lines = [
            l.strip() for l in cell_texts[1].split("\n")
            if l.strip()]
        name = name_lines[0] if name_lines else ""
        # 第二行可能是认证信息/描述
        desc = name_lines[1] if len(name_lines) > 1 else ""

        if not name:
            return None

        return {
            "rank": rank,
            "name": name,
            "desc": desc,
            "video_id": "",
            "live_count": cell_texts[2] if len(cell_texts) > 2 else "",
            "total_viewers": cell_texts[3] if len(cell_texts) > 3 else "",
            "avg_viewers": cell_texts[4] if len(cell_texts) > 4 else "",
            "est_sales_volume": cell_texts[5] if len(cell_texts) > 5 else "",
            "est_sales_amount": cell_texts[6] if len(cell_texts) > 6 else "",
            "bio": "",
            "collect_time": datetime.now().strftime(
                "%Y-%m-%d %H:%M"),
            "source": "友望数据",
            "bd_status": "",
        }
    except Exception as e:
        print(f"[extract] 解析行 {index} 失败: {e}")
        return None


async def get_contact_info(page: Page, row) -> dict:
    """点击详情按钮进入达人详情页，提取简介原文

    详情按钮是 div.curp.orange.option-btns，点击后在新 tab 打开。
    简介原文包含非标准格式的联系方式，后续在飞书中处理。
    """
    result = {"bio": ""}
    detail_page = None
    try:
        try:
            await row.scroll_into_view_if_needed(timeout=5000)
            await asyncio.sleep(0.5)
        except Exception:
            pass

        detail_btn = row.locator(".option-btns").first
        if await detail_btn.count() == 0:
            detail_btn = row.get_by_text("详情").first

        async with page.context.expect_page(
                timeout=15000) as new_pg:
            await detail_btn.click(timeout=10000)
        detail_page = await new_pg.value
        await detail_page.wait_for_load_state(
            "domcontentloaded")
        await _human_delay(multiplier=2.0)

        result = await _extract_detail_bio(detail_page)
    except Exception as e:
        safe_e = str(e).encode("gbk", errors="replace").decode(
            "gbk", errors="replace")
        print(f"[extract] 获取详情失败: {safe_e}")
    finally:
        if detail_page and not detail_page.is_closed():
            await detail_page.close()
        await asyncio.sleep(random.uniform(1.0, 2.0))
    return result


async def _extract_detail_bio(detail_page: Page) -> dict:
    """在详情页提取简介原文"""
    result = {"bio": ""}

    try:
        # 简介在 .inner-intro 元素中
        intro = detail_page.locator(".inner-intro")
        if await intro.count() > 0:
            text = (await intro.first.inner_text()).strip()
            # 去掉"简介："前缀
            if text.startswith("简介：") or text.startswith("简介:"):
                text = text[3:].strip()
            result["bio"] = text
        else:
            # 回退：从 body 文本中找简介
            body = await detail_page.inner_text("body")
            for line in body.split("\n"):
                l = line.strip()
                if l.startswith("简介：") or l.startswith("简介:"):
                    result["bio"] = l[3:].strip()
                    break

        if result["bio"]:
            bio_short = result["bio"][:60]
            safe = bio_short.encode("gbk", errors="replace").decode(
                "gbk", errors="replace")
            print(f"[extract] 简介: {safe}...")
        else:
            print("[extract] 未找到简介")
    except Exception as e:
        safe_e = str(e).encode("gbk", errors="replace").decode(
            "gbk", errors="replace")
        print(f"[extract] 提取简介失败: {safe_e}")
    return result


async def scroll_for_more(page: Page, current_count: int) -> bool:
    """滚动页面加载更多数据

    返回 True 表示加载了新数据，False 表示没有更多了。
    友望的滚动容器是 .rank-info-wrapper
    """
    try:
        # 使用 JS 直接滚动 .rank-info-wrapper 容器
        scrolled = await page.evaluate("""() => {
            const el = document.querySelector('.rank-info-wrapper');
            if (!el) return { found: false };
            const before = el.scrollTop;
            const maxScroll = el.scrollHeight - el.clientHeight;
            // 滚动到底部
            el.scrollTop = el.scrollHeight;
            return {
                found: true,
                before: before,
                after: el.scrollTop,
                maxScroll: maxScroll
            };
        }""")

        if not scrolled.get("found"):
            print("[scroll] 未找到滚动容器 .rank-info-wrapper")
            return False

        # 等待新数据加载
        await asyncio.sleep(3)

        # 检查是否有新数据
        new_count = await page.locator(".list-row").count()
        if new_count > current_count:
            print(f"[scroll] 加载了 {new_count - current_count} 条新数据"
                  f"（共 {new_count} 条）")
            return True

        # 检查是否已到底部
        if scrolled["before"] >= scrolled["maxScroll"] - 10:
            print("[scroll] 已滚动到底部")

        return False
    except Exception as e:
        safe_e = str(e).encode("gbk", errors="replace").decode(
            "gbk", errors="replace")
        print(f"[scroll] 滚动失败: {safe_e}")
        return False