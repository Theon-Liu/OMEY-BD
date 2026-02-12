"""操作模块：pyautogui 封装"""
import time
import pyautogui
import pyperclip
from pathlib import Path

# 禁用 pyautogui 的暂停和故障保护
pyautogui.PAUSE = 0.1
pyautogui.FAILSAFE = True  # 鼠标移到左上角可中止


class Actions:
    """屏幕操作封装"""

    def __init__(self, config: dict):
        wecom_cfg = config.get('wecom', {})
        self.delay = wecom_cfg.get('action_delay', 0.5)
        self.timeout = wecom_cfg.get('wait_timeout', 10)

    def click(self, x: int, y: int):
        """点击指定坐标"""
        pyautogui.click(x, y)
        time.sleep(self.delay)

    def double_click(self, x: int, y: int):
        """双击指定坐标"""
        pyautogui.doubleClick(x, y)
        time.sleep(self.delay)

    def right_click(self, x: int, y: int):
        """右键点击"""
        pyautogui.rightClick(x, y)
        time.sleep(self.delay)

    def type_text(self, text: str, interval: float = 0.05):
        """输入文本（英文/数字）"""
        pyautogui.typewrite(text, interval=interval)
        time.sleep(self.delay)

    def type_chinese(self, text: str):
        """输入中文（通过剪贴板）"""
        pyperclip.copy(text)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(self.delay)

    def paste(self):
        """粘贴剪贴板内容"""
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(self.delay)

    def copy(self):
        """复制选中内容"""
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(self.delay)

    def press(self, key: str):
        """按键"""
        pyautogui.press(key)
        time.sleep(self.delay)

    def hotkey(self, *keys):
        """组合键"""
        pyautogui.hotkey(*keys)
        time.sleep(self.delay)

    def move_to(self, x: int, y: int):
        """移动鼠标"""
        pyautogui.moveTo(x, y)

    def scroll(self, clicks: int, x: int = None, y: int = None):
        """滚动鼠标（正数向上，负数向下）"""
        pyautogui.scroll(clicks, x, y)
        time.sleep(self.delay)

    def find_image(self, image_path: str, confidence: float = 0.9) -> tuple:
        """图像匹配，返回中心坐标，找不到返回 None"""
        try:
            location = pyautogui.locateCenterOnScreen(
                image_path, confidence=confidence
            )
            return location
        except pyautogui.ImageNotFoundException:
            return None

    def click_image(self, image_path: str, confidence: float = 0.9) -> bool:
        """找到图像并点击，成功返回 True"""
        location = self.find_image(image_path, confidence)
        if location:
            self.click(location.x, location.y)
            return True
        return False

    def wait_for_image(self, image_path: str, confidence: float = 0.9) -> tuple:
        """等待图像出现，超时返回 None"""
        start = time.time()
        while time.time() - start < self.timeout:
            location = self.find_image(image_path, confidence)
            if location:
                return location
            time.sleep(0.5)
        return None

    def drag_file(self, file_path: str, x: int, y: int):
        """拖拽文件到指定位置（通过剪贴板）"""
        # Windows 下直接拖拽文件比较复杂，改用复制粘贴
        # 先用资源管理器复制文件，再在目标位置粘贴
        pass

    def send_file_via_clipboard(self, file_path: str):
        """通过剪贴板发送文件"""
        import win32clipboard
        import win32con
        from pathlib import Path

        path = Path(file_path).resolve()
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        # 将文件路径放入剪贴板
        win32clipboard.OpenClipboard()
        try:
            win32clipboard.EmptyClipboard()
            # CF_HDROP 格式
            data = bytes(str(path) + '\0', 'utf-16-le')
            win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, str(path))
        finally:
            win32clipboard.CloseClipboard()

        # 粘贴
        self.paste()
