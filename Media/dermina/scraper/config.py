"""配置常量"""
from pathlib import Path

# === 路径 ===
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
COOKIE_FILE = DATA_DIR / "cookies.json"

# === 微信小店 ===
WX_STORE_BASE = "https://store.weixin.qq.com"
WX_STORE_LOGIN = f"{WX_STORE_BASE}/shop/goods/list"
# 优选联盟 - 达人广场（找达人）
TALENT_SQUARE_URL = f"{WX_STORE_BASE}/shop/findersquare/find"

# === 浏览器 ===
HEADLESS = False
VIEWPORT = {"width": 1440, "height": 900}
CDP_PORT = 9222  # Chrome 调试端口，用于复用浏览器实例
LOGIN_TIMEOUT_SEC = 360
PAGE_LOAD_TIMEOUT_MS = 30000
ACTION_DELAY_SEC = 2  # 操作间隔，避免反爬
# 反风控：随机延迟范围（秒）
DELAY_MIN = 1.5
DELAY_MAX = 4.0

# === 采集参数 ===
DEFAULT_PAGES = 5
BATCH_SIZE = 50  # 飞书写入批次大小

# === 飞书多维表格 ===
FEISHU_APP_ID = "cli_a903d3c1d0719bc2"
FEISHU_APP_SECRET = "TnVYLyEhHrPwp6l1uK5YHhwjj5dcYGMS"
FEISHU_APP_TOKEN = "Q5Uhbc3HWaM2WRsnHofcYJ2Pnlb"
FEISHU_TABLE_ID = "tblghRO1MA0zatgz"
