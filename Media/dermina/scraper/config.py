"""配置常量 — 从 config.yaml 加载，缺失时使用默认值"""
import yaml
from pathlib import Path

# === 路径 ===
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
COOKIE_FILE = DATA_DIR / "cookies.json"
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
HEADLESS = _browser.get("headless", False)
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
DEFAULT_PAGES = _scrape.get("pages", 5)
BATCH_SIZE = _scrape.get("batch_size", 50)

# === 飞书多维表格 ===
FEISHU_APP_ID = _feishu.get("app_id", "")
FEISHU_APP_SECRET = _feishu.get("app_secret", "")
FEISHU_APP_TOKEN = _feishu.get("app_token", "")
FEISHU_TABLE_ID = _feishu.get("table_id", "")
