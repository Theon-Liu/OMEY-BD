# scraper_youwang 技术文档

友望数据平台（youwant.cn）直播带货榜达人采集工具。

## 架构概览

```
scraper_youwang/
├── main.py             # 主入口，浏览器管理 + 采集流程编排
├── config.py           # 配置加载（frozen-aware 路径）
├── cookie_manager.py   # Cookie 持久化 + 手机号密码自动登录
├── navigator.py        # 榜单导航 + 榜单类型切换（日/周/月榜）
├── extractor.py        # 数据提取（列表滚动加载 + 详情页简介）
├── feishu_writer.py    # 飞书多维表格 API 写入
└── build/              # PyInstaller 打包配置
    ├── build_entry.py  # 打包入口脚本
    ├── youwang.spec    # PyInstaller spec 文件
    └── build.bat       # 一键构建脚本
```

## 与 scraper_wxstore 的差异

| 维度 | wxstore | youwang |
|------|---------|---------|
| 登录方式 | 微信扫码 | 手机号+密码（可自动填写） |
| DOM 结构 | `table > tbody > tr` | `div.list-row > div.col-cell` |
| 分页方式 | 点击下一页按钮 | 滚动加载（无限滚动） |
| 联系方式 | popover 弹窗（微信/手机） | 详情页简介原文（非标准格式） |
| 榜单切换 | 筛选器 | el-button-group（日/周/月榜） |
| CDP 端口 | 9222 | 9223（避免冲突） |

## 核心技术决策

### 1. 浏览器复用策略（CDP）

与 wxstore 相同，通过 CDP 端口复用 Chrome 实例。

```python
# main.py
CDP_PORT = 9223  # 与 wxstore 的 9222 区分

# 启动命令
cmd = [
    chrome_path,
    f"--remote-debugging-port={CDP_PORT}",
    f"--user-data-dir={DATA_DIR}/chrome_profile",
]
```

**端口隔离**：wxstore 使用 9222，youwang 使用 9223，两个工具可同时运行。

### 2. 自动登录（手机号+密码）

**与 wxstore 的区别**：友望支持账号密码登录，可自动填写。

```python
# cookie_manager.py: ensure_login()
async def ensure_login(page, context):
    # 检查是否已登录（页面有"工作台"链接）
    if await page.locator("text=工作台").count() > 0:
        return True

    # 自动填写手机号和密码
    await page.fill("input[placeholder*='手机']", PHONE)
    await page.fill("input[type='password']", PASSWORD)
    await page.click("button:has-text('登录')")

    # 等待登录成功（可能需要验证码，人工处理）
    await page.wait_for_selector("text=工作台", timeout=LOGIN_TIMEOUT_SEC * 1000)
```

**验证码处理**：首次登录可能触发验证码，需要人工输入，程序等待。

### 3. 榜单类型切换

**DOM 结构**：el-button-group 组件

```python
# navigator.py: switch_rank_type()
async def switch_rank_type(page, rank_type: str):
    """切换榜单类型：日榜/周榜/月榜"""
    btn = page.locator(f".el-button-group button:has-text('{rank_type}')")

    # 检查是否已激活
    classes = await btn.get_attribute("class") or ""
    if "el-button--primary" in classes:
        return  # 已经是目标榜单

    await btn.click()
    await page.wait_for_timeout(2000)  # 等待数据刷新
```

### 4. 滚动加载分页

**与 wxstore 的区别**：无分页按钮，通过滚动触发加载。

```python
# extractor.py: scroll_for_more()
async def scroll_for_more(page, current_count: int) -> bool:
    """滚动加载更多数据"""
    # 滚动到列表底部
    wrapper = page.locator(".rank-info-wrapper")
    await wrapper.evaluate("el => el.scrollTop = el.scrollHeight")

    await page.wait_for_timeout(2000)

    # 检查是否有新数据
    new_count = await page.locator(".list-row").count()
    return new_count > current_count
```

**防无限循环**：连续 5 次滚动无新数据则停止。

```python
# main.py
max_scroll_retries = 5
no_new_count = 0

while len(all_talents) < target:
    # ... 采集逻辑 ...

    if cur_count <= prev_count:
        no_new_count += 1
    else:
        no_new_count = 0

    if no_new_count >= max_scroll_retries:
        print("[info] 滚动多次无新数据，停止采集")
        break
```

## 数据提取流程

### 列表页提取

**DOM 结构**：`div.list-row > div.col-cell`（非 HTML table）

```python
# extractor.py: extract_talent_list()
async def extract_talent_list(page) -> list[dict]:
    rows = page.locator(".list-row")
    count = await rows.count()

    talents = []
    for i in range(count):
        row = rows.nth(i)
        cells = row.locator(".col-cell")

        talent = {
            "rank": await cells.nth(0).inner_text(),
            "name": await cells.nth(1).inner_text(),
            "live_count": await cells.nth(2).inner_text(),
            "est_sales_amount": await cells.nth(3).inner_text(),
            "est_sales_volume": await cells.nth(4).inner_text(),
            "avg_viewers": await cells.nth(5).inner_text(),
            "total_viewers": await cells.nth(6).inner_text(),
        }
        talents.append(talent)

    return talents
```

### 详情页简介提取

**与 wxstore 的区别**：联系方式在详情页简介中，格式非标准（emoji + 微信号混排）。

```python
# extractor.py: get_contact_info()
async def get_contact_info(page, row) -> dict:
    """点击达人行，进入详情页提取简介"""
    # 点击进入详情页
    await row.click()
    await page.wait_for_selector(".inner-intro", timeout=10000)

    # 提取简介原文
    intro = await page.locator(".inner-intro").inner_text()

    # 返回上一页
    await page.go_back()

    return {"bio": intro}
```

**简介格式示例**：
```
📱微信：abc123456
商务合作请私信
```

**后处理策略**：简介原文写入飞书，在飞书中人工或公式提取联系方式。

### Windows 编码兼容

**问题**：简介含 emoji，Windows 终端 GBK 编码无法显示。

```python
# 安全打印（避免 UnicodeEncodeError）
def safe_print(text):
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("gbk", errors="replace").decode("gbk"))
```

## 飞书集成

### 字段映射（15 字段）

```python
# feishu_writer.py
FIELD_MAP = {
    "name": "达人名称",
    "video_id": "视频号",
    "rank": "排名",
    "live_count": "直播场次",
    "est_sales_amount": "预估销售额",
    "est_sales_volume": "预估销量",
    "avg_sales": "场均销售额",
    "avg_viewers": "场均观看人次",
    "fans": "粉丝数",
    "bio": "达人简介",
    "collect_time": "采集时间",
    "source": "来源平台",
    "bd_status": "BD状态",
}
```

### 字段类型

```python
# 所有字段为文本类型（type=1）
# 采集时间为日期类型（type=5）
```

## 打包策略

与 wxstore 相同，使用 PyInstaller onedir 模式。

### 端口隔离配置

```yaml
# config.yaml
browser:
  cdp_port: 9223  # 与 wxstore 的 9222 区分
```

### 最终交付物

```
exe/
├── scraper_youwang.exe   # 主程序
├── config.yaml           # 配置文件（用户编辑）
├── 使用说明.md           # 使用手册
└── _internal/            # 运行时依赖
```

## 命令行参数

```bash
scraper_youwang.exe [参数]

--target N       采集 N 个新达人
--no-feishu      不写入飞书
--no-contact     不提取详情页简介
--max-contact N  每页最多提取 N 个简介
```

## 已知限制

1. **验证码**：首次登录可能触发，需人工输入
2. **滚动加载**：数据量大时可能需要多次滚动
3. **简介格式**：非标准，需后处理提取联系方式
4. **编码问题**：终端输出 emoji 需要特殊处理
