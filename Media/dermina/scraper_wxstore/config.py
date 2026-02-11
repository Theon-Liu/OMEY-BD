"""配置常量 — 从 config.yaml 加载，缺失时使用默认值

路径策略：
  - 开发模式：基于 scraper_wxstore/ 的上级目录（项目根目录）
  - 打包模式（exe）：基于 exe 所在目录
  config.yaml 和 data/ 都在 exe 同级，用户可直接编辑
"""
import sys
import yaml
from pathlib import Path

# === 路径（自动适配 exe 打包环境） ===
if getattr(sys, "frozen", False):
    # PyInstaller 打包后，sys.executable 指向 exe 文件
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    # 开发模式，scraper_wxstore/ 的上级就是项目根目录
    BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
COOKIE_FILE = DATA_DIR / "cookies.json"

# config.yaml 查找顺序：exe 同级 → scraper/ 目录内
_CONFIG_FILE = BASE_DIR / "config.yaml"
if not _CONFIG_FILE.exists():
    _CONFIG_FILE = Path(__file__).resolve().parent / "config.yaml"

# === 加载 YAML ===
_cfg = {}
if _CONFIG_FILE.exists():
    with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
        _cfg = yaml.safe_load(f) or {}
else:
    print(f"[config] 未找到 {_CONFIG_FILE}，使用默认值")

_feishu = _cfg.get("feishu", {})
_browser = _cfg.get("browser", {})
_delay = _cfg.get("delay", {})
_scrape = _cfg.get("scrape", {})

# === 微信小店 ===
WX_STORE_BASE = "https://store.weixin.qq.com"
WX_STORE_LOGIN = f"{WX_STORE_BASE}/shop/goods/list"
TALENT_SQUARE_URL = f"{WX_STORE_BASE}/shop/findersquare/find"

# === 浏览器 ===
HEADLESS = not _browser.get("show_browser", True)  # show_browser=True → headless=False
VIEWPORT = {
    "width": _browser.get("viewport_width", 1440),
    "height": _browser.get("viewport_height", 900),
}
CDP_PORT = _browser.get("cdp_port", 9222)
LOGIN_TIMEOUT_SEC = _browser.get("login_timeout_sec", 360)
PAGE_LOAD_TIMEOUT_MS = _browser.get("page_load_timeout_ms", 30000)
ACTION_DELAY_SEC = _delay.get("action", 2)
DELAY_MIN = _delay.get("min", 1.5)
DELAY_MAX = _delay.get("max", 4.0)

# === 采集参数 ===
TARGET = _scrape.get("target", 20)             # 每次运行要采集的新达人数量
MAX_PAGES = _scrape.get("max_pages", 5)        # 翻页上限，防止无限翻页
BATCH_SIZE = _scrape.get("batch_size", 50)     # 飞书 API 单次写入的记录条数
USE_FEISHU = _scrape.get("use_feishu", True)   # True=写入飞书表格
EXTRACT_CONTACT = _scrape.get("extract_contact", True)  # True=提取联系方式
EXTRACT_DETAIL = _scrape.get("extract_detail", True)    # True=打开详情页提取客单价等

# === 飞书多维表格 ===
FEISHU_APP_ID = _feishu.get("app_id", "")
FEISHU_APP_SECRET = _feishu.get("app_secret", "")
FEISHU_APP_TOKEN = _feishu.get("app_token", "")
FEISHU_TABLE_ID = _feishu.get("table_id", "")
