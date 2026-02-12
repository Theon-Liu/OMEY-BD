"""友望数据平台配置常量 — 从 config.yaml 加载，缺失时使用默认值"""
import sys
import yaml
from pathlib import Path

# === 路径（frozen-aware）===
if getattr(sys, "frozen", False):
    # PyInstaller 打包后：exe 所在目录
    BASE_DIR = Path(sys.executable).resolve().parent
    _CONFIG_FILE = BASE_DIR / "config.yaml"
else:
    # 开发环境：项目根目录（scraper_youwang/ 的上级）
    BASE_DIR = Path(__file__).resolve().parent.parent
    _CONFIG_FILE = Path(__file__).resolve().parent / "config.yaml"

DATA_DIR = BASE_DIR / "data"
COOKIE_FILE = DATA_DIR / "yw_cookies.json"

# === 加载 YAML ===
_cfg = {}
if _CONFIG_FILE.exists():
    with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
        _cfg = yaml.safe_load(f) or {}
else:
    print(f"[config] 未找到 {_CONFIG_FILE}，使用默认值")

_yw = _cfg.get("youwang", {})
_feishu = _cfg.get("feishu", {})
_browser = _cfg.get("browser", {})
_delay = _cfg.get("delay", {})
_scrape = _cfg.get("scrape", {})

# === 友望平台 ===
YW_BASE = "https://www.youwant.cn"
YW_LOGIN_URL = f"{YW_BASE}/home/#/search/blogger"
YW_RANK_URL = f"{YW_BASE}/home/#/liveSearch/saleRank"
YW_PHONE = _yw.get("phone", "")
YW_PASSWORD = _yw.get("password", "")

# === 浏览器 ===
HEADLESS = not _browser.get("show_browser", True)  # show_browser=True → headless=False
VIEWPORT = {
    "width": _browser.get("viewport_width", 1440),
    "height": _browser.get("viewport_height", 900),
}
CDP_PORT = _browser.get("cdp_port", 9222)
CHROME_PATH = _browser.get("chrome_path", "")
LOGIN_TIMEOUT_SEC = _browser.get("login_timeout_sec", 120)
PAGE_LOAD_TIMEOUT_MS = _browser.get("page_load_timeout_ms", 30000)
ACTION_DELAY_SEC = _delay.get("action", 2)
DELAY_MIN = _delay.get("min", 1.5)
DELAY_MAX = _delay.get("max", 4.0)

# === 采集参数 ===
TARGET = _scrape.get("target", 20)             # 每次运行要采集的新达人数量
RANK_TYPE = _scrape.get("rank_type", "月榜")   # 榜单类型：日榜/周榜/月榜
BATCH_SIZE = _scrape.get("batch_size", 50)     # 飞书 API 单次写入的记录条数
USE_FEISHU = _scrape.get("use_feishu", True)   # True=写入飞书表格
EXTRACT_CONTACT = _scrape.get("extract_contact", True)  # True=提取详情页简介

# === 飞书多维表格 ===
FEISHU_APP_ID = _feishu.get("app_id", "")
FEISHU_APP_SECRET = _feishu.get("app_secret", "")
FEISHU_APP_TOKEN = _feishu.get("app_token", "")
FEISHU_TABLE_ID = _feishu.get("table_id", "")
