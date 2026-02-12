# scraper_wxstore 技术文档

微信小店优选联盟达人广场自动化采集工具。

## 架构概览

```
scraper_wxstore/
├── main.py             # 主入口，浏览器管理 + 采集流程编排
├── config.py           # 配置加载（frozen-aware 路径）
├── cookie_manager.py   # Cookie 持久化 + 登录状态检测
├── navigator.py        # SPA 导航 + Shadow DOM 弹窗处理
├── extractor.py        # 数据提取（列表 + 详情页 + 联系方式）
├── feishu_writer.py    # 飞书多维表格 API 写入
└── build/              # PyInstaller 打包配置
    ├── build_entry.py  # 打包入口脚本
    ├── wxstore.spec    # PyInstaller spec 文件
    └── build.bat       # 一键构建脚本
```

## 核心技术决策

### 1. 浏览器复用策略（CDP）

**问题**：每次启动新浏览器需要重新扫码登录，用户体验差。

**方案**：通过 Chrome DevTools Protocol (CDP) 端口复用用户 Chrome 实例。

```python
# main.py: get_browser()
CDP_PORT = 9222  # 固定端口

# 检查端口是否已开放
def _port_open():
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", CDP_PORT)) == 0

# 端口未开放 → 启动新 Chrome 进程
if not _port_open():
    cmd = [
        chrome_path,
        f"--remote-debugging-port={CDP_PORT}",
        f"--user-data-dir={DATA_DIR}/chrome_profile",
        "--no-first-run",
    ]
    subprocess.Popen(cmd)

# 通过 CDP 连接
browser = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{CDP_PORT}")
```

**优势**：
- 脚本结束后浏览器保持运行，登录状态持久化
- 下次运行直接连接已有实例，无需重新登录
- chrome_profile 目录保存完整浏览器状态

### 2. Chrome 路径发现（frozen-aware）

**问题**：打包成 exe 后，`os.environ` 和 Playwright 内置 chromium 均不可用。

**方案**：硬编码 Windows 常见安装路径，按优先级查找。

```python
# main.py: _find_chrome()
def _find_chrome(p, shutil):
    # 1. config.yaml 用户指定
    if CHROME_PATH and Path(CHROME_PATH).exists():
        return CHROME_PATH

    # 2. 系统 PATH
    for name in ("chrome", "chromium", "google-chrome", "msedge"):
        if found := shutil.which(name):
            return found

    # 3. Windows 硬编码路径（核心）
    candidates = [
        Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe",
        Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
        Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"),
    ]
    for c in candidates:
        if c.exists():
            return str(c)

    # 4. Playwright chromium（仅开发环境）
    if not getattr(sys, "frozen", False):
        return p.chromium.executable_path
```

### 3. Shadow DOM 穿透

**问题**：微信小店使用 micro-app 微前端，内容在 Shadow DOM 中，`page.evaluate()` 无法访问。

**方案**：使用 Playwright locator（自动穿透 Shadow DOM）。

```python
# 正确：locator 自动穿透
rows = page.locator("table tbody tr")

# 错误：evaluate 无法访问 Shadow DOM
# rows = await page.evaluate("document.querySelectorAll('tr')")
```

### 4. 弹窗处理策略

**问题**：页面加载时会弹出各种公告/提示弹窗，阻挡后续操作。

**方案**：4 策略并行尝试关闭弹窗。

```python
# navigator.py: close_dialogs()
strategies = [
    ("text=我知道了", "文本按钮"),           # 通用确认按钮
    ("[class*='close']", "关闭图标"),        # 关闭按钮
    ("[class*='modal'] button", "弹窗按钮"), # modal 内按钮
    ("div[class*='mask']", "遮罩层"),        # 点击遮罩关闭
]
for selector, desc in strategies:
    btn = page.locator(selector).first
    if await btn.count() > 0 and await btn.is_visible():
        await btn.click(force=True)  # force 跳过可点击检查
```

## 数据提取流程

### 列表页提取

**DOM 结构**：`table > tbody > tr`

```python
# extractor.py: extract_talent_list()
rows = page.locator("table tbody tr")
count = await rows.count()

for i in range(count):
    row = rows.nth(i)
    cells = row.locator("td")

    talent = {
        "name": await cells.nth(0).inner_text(),
        "fans": await cells.nth(2).inner_text(),
        "sales": await cells.nth(3).inner_text(),
    }
```

**JS 回退**：若 locator 失败，尝试 JS 注入检测行数。

```python
# 可见行检测（JS 注入）
js_count = await page.evaluate("""
    () => document.querySelectorAll('table tbody tr').length
""")
```

### 详情页提取

**触发方式**：点击"详情"按钮，新标签页打开。

```python
# extractor.py: get_detail_info()
async with page.context.expect_page() as new_page_info:
    await detail_btn.click()
detail_page = await new_page_info.value

# 提取字段
score = await detail_page.locator(".score-value").inner_text()
unit_price = await detail_page.locator(".unit-price").inner_text()
```

### 联系方式提取（Popover）

**关键约束**：联系方式是 popover 而非 dialog，点击"联系"按钮后在按钮下方弹出。

**禁止 force=True**：force 会跳过元素交互检查，导致 popover 不弹出。

```python
# extractor.py: get_contact_info()
# 正确：不用 force
await contact_btn.click()

# 等待 popover 出现
await page.get_by_text("可通过").wait_for(timeout=5000)

# 提取 popover 内容
popover = page.locator("[class*='contact']:visible")
text = await popover.inner_text()

# 正则提取
phone = re.search(r"1[3-9]\d{9}", text)
wechat = re.search(r"[a-zA-Z0-9_-]{4,20}", text)
```

**频率限制**：联系方式查看有每日账号级配额（约 20-30 次），超出后全部禁用。

## 飞书集成

### 字段映射

```python
# feishu_writer.py
FIELD_MAP = {
    "name": "达人名称",
    "contact": "微信号",
    "phone": "手机号",
    "fans": "粉丝数",
    "sales": "带货销售额",
    "unit_price": "客单价",
    "score": "评分",
    "collect_time": "采集时间",
}
```

### 去重机制

```python
# 采集前读取已有达人名称
existing = get_existing_names()  # 返回 set

# 采集时跳过已存在
for talent in talents:
    if talent["name"] in existing:
        continue  # 跳过
```

### 批量写入

```python
# 分批写入，每批 50 条
for i in range(0, len(talents), BATCH_SIZE):
    batch = talents[i:i+BATCH_SIZE]
    records = [{"fields": {...}} for t in batch]
    requests.post(url, json={"records": records})
```

## 打包策略

### PyInstaller onedir 模式

**原因**：Playwright driver 含 node.exe（~86MB），onefile 每次启动都要解压，太慢。

```python
# wxstore.spec
from PyInstaller.utils.hooks import collect_all

datas, binaries, hiddenimports = collect_all('playwright')

a = Analysis(
    ['build_entry.py'],
    datas=datas,
    binaries=binaries,
    hiddenimports=hiddenimports + ['scraper_wxstore.*'],
)
```

### frozen-aware 路径

```python
# config.py
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent  # exe 所在目录
else:
    BASE_DIR = Path(__file__).resolve().parent.parent  # 开发目录
```

## 命令行参数

```bash
scraper_wxstore.exe [参数]

--target N       采集 N 个新达人
--max-pages N    最多翻 N 页
--no-feishu      不写入飞书
--no-contact     不提取联系方式
--no-detail      不打开详情页
--max-contact N  每页最多提取 N 个联系方式
```

## 已知限制

1. **联系方式配额**：每日账号级限制，约 20-30 次
2. **Shadow DOM**：必须用 locator，不能用 evaluate
3. **弹窗拦截**：页面可能随时弹窗，需要持续处理
4. **登录态**：依赖 chrome_profile，清空后需重新扫码
