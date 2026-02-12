"""测试脚本：截图企业微信 → 调 API 识别按钮位置"""
import sys
import io
import base64
import ctypes
import ctypes.wintypes as wintypes
import requests
from PIL import ImageGrab

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 配置
API_KEY = "sk-Pw7UlptMR6rUkSL1QcggG3jOczVTEG2h0GWqYXt2B0zOxA7y"
BASE_URL = "https://api.lvis.lol/v1"
MODEL = "gpt-4o-mini"
PROXY = None  # "http://127.0.0.1:10808"

# 1. 找到企业微信窗口
print("[1] 查找企业微信窗口...")
hwnd = ctypes.windll.user32.FindWindowW(None, "企业微信")
if not hwnd:
    print("找不到企业微信窗口，请确保已打开")
    sys.exit(1)

# 获取窗口位置
rect = wintypes.RECT()
ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
bbox = (rect.left, rect.top, rect.right, rect.bottom)
print(f"    窗口位置: {bbox}")
print(f"    窗口大小: {rect.right-rect.left} x {rect.bottom-rect.top}")

# 2. 截图
print("[2] 截取企业微信窗口...")
screenshot = ImageGrab.grab(bbox=bbox)
buf = io.BytesIO()
screenshot.save(buf, format='PNG')
image_bytes = buf.getvalue()
image_b64 = base64.b64encode(image_bytes).decode('utf-8')
print(f"    截图大小: {len(image_bytes)} bytes")

# 保存截图供查看
screenshot.save("test_screenshot.png")
print("    已保存为 test_screenshot.png")

# 3. 调用 API
print("[3] 调用视觉模型识别...")
prompt = (
    "这是企业微信的截图。请找到左侧导航栏中的'通讯录'图标/按钮。"
    "返回它在图片中的中心坐标（像素），格式：{\"x\": 123, \"y\": 456}。"
    "只返回 JSON，不要其他文字。"
)

resp = requests.post(
    f"{BASE_URL}/chat/completions",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    },
    json={
        "model": MODEL,
        "max_tokens": 256,
        "messages": [{
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{image_b64}"
                    }
                },
                {
                    "type": "text",
                    "text": prompt
                }
            ]
        }]
    },
    proxies={"https": PROXY},
    timeout=60
)

print(f"    HTTP 状态码: {resp.status_code}")

if resp.status_code == 200:
    result = resp.json()
    content = result['choices'][0]['message']['content']
    print(f"\n[结果] 模型返回:\n{content}")
else:
    print(f"\n[错误] {resp.status_code}: {resp.text[:500]}")
