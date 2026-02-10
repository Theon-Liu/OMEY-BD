"""友望数据平台配置常量"""
from pathlib import Path

# === 路径 ===
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
COOKIE_FILE = DATA_DIR / "yw_cookies.json"

# === 友望平台 ===
YW_BASE = "https://www.youwant.cn"
YW_LOGIN_URL = f"{YW_BASE}/home/#/search/blogger"  # 内页，有已登录标志
YW_RANK_URL = f"{YW_BASE}/home/#/liveSearch/saleRank"  # 内部直播带货榜
YW_PHONE = "13764558487"
YW_PASSWORD = "yzj123456"

# === 浏览器 ===
HEADLESS = False
VIEWPORT = {"width": 1440, "height": 900}
CDP_PORT = 9222
LOGIN_TIMEOUT_SEC = 120
PAGE_LOAD_TIMEOUT_MS = 30000
ACTION_DELAY_SEC = 2
DELAY_MIN = 1.5
DELAY_MAX = 4.0

# === 采集参数 ===
DEFAULT_PAGES = 5
BATCH_SIZE = 50

# === 飞书多维表格 ===
FEISHU_APP_ID = "cli_a903d3c1d0719bc2"
FEISHU_APP_SECRET = "TnVYLyEhHrPwp6l1uK5YHhwjj5dcYGMS"
FEISHU_APP_TOKEN = "VgFVbKTQ1aIxsHsZTLNclydAnGg"
FEISHU_TABLE_ID = "tbly6TXUAJWaNQhN"
