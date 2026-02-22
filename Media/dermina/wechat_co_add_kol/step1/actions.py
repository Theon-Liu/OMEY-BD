"""操作模块：pyautogui 封装，带反风控人性化模拟"""
import random
import time
import struct
import pyautogui
import pyperclip
import win32clipboard
from pathlib import Path

# 禁用 pyautogui 的暂停和故障保护
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True  # 鼠标移到左上角可中止


class Actions:
    """屏幕操作封装（带人性化模拟）"""

    def __init__(self, config: dict):
        wecom_cfg = config.get('wecom', {})
        anti_cfg = config.get('anti_detection', {})

        self.timeout = wecom_cfg.get('wait_timeout', 10)

        # 反风控配置
        self.click_delay = anti_cfg.get('click_delay', [0.3, 1.0])
        self.type_delay = anti_cfg.get('type_delay', [0.05, 0.2])
        self.mouse_move_duration = anti_cfg.get('mouse_move_duration', [0.2, 0.5])
        self.mouse_offset = anti_cfg.get('mouse_offset', 3)
        self.bezier_mouse = anti_cfg.get('bezier_mouse', True)

    def _random_delay(self, min_sec: float = None, max_sec: float = None):
        """随机延迟，模拟人类反应时间"""
        if min_sec is None:
            min_sec = self.click_delay[0]
        if max_sec is None:
            max_sec = self.click_delay[1]
        time.sleep(random.uniform(min_sec, max_sec))

    def _add_offset(self, x: int, y: int) -> tuple:
        """添加随机偏移，模拟人类点击不精确"""
        offset = self.mouse_offset
        return x + random.randint(-offset, offset), y + random.randint(-offset, offset)

    def _human_move_to(self, x: int, y: int):
        """人性化鼠标移动（贝塞尔曲线轨迹）"""
        start_x, start_y = pyautogui.position()

        if not self.bezier_mouse:
            duration = random.uniform(*self.mouse_move_duration)
            pyautogui.moveTo(x, y, duration=duration)
            return

        # 生成控制点（轻微弯曲的路径）
        ctrl_x = (start_x + x) // 2 + random.randint(-50, 50)
        ctrl_y = (start_y + y) // 2 + random.randint(-30, 30)

        # 分步移动
        steps = random.randint(10, 20)
        for i in range(steps + 1):
            t = i / steps
            px = (1-t)**2 * start_x + 2*(1-t)*t * ctrl_x + t**2 * x
            py = (1-t)**2 * start_y + 2*(1-t)*t * ctrl_y + t**2 * y
            pyautogui.moveTo(int(px), int(py))
            time.sleep(random.uniform(0.01, 0.03))

    def click(self, x: int, y: int):
        """模拟人类点击：移动鼠标 -> 短暂停顿 -> 点击"""
        target_x, target_y = self._add_offset(x, y)
        self._human_move_to(target_x, target_y)
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.click()
        self._random_delay()

    def double_click(self, x: int, y: int):
        """模拟人类双击"""
        target_x, target_y = self._add_offset(x, y)
        self._human_move_to(target_x, target_y)
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.doubleClick()
        self._random_delay()

    def right_click(self, x: int, y: int):
        """模拟人类右键点击"""
        target_x, target_y = self._add_offset(x, y)
        self._human_move_to(target_x, target_y)
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.rightClick()
        self._random_delay()

    def type_text(self, text: str):
        """模拟人类输入：每个字符间隔随机"""
        for char in text:
            pyautogui.press(char)
            time.sleep(random.uniform(*self.type_delay))
        self._random_delay(0.2, 0.5)

    def type_chinese(self, text: str):
        """模拟人类粘贴中文"""
        pyperclip.copy(text)
        time.sleep(random.uniform(0.1, 0.3))
        pyautogui.hotkey('ctrl', 'v')
        self._random_delay()

    def paste(self):
        """粘贴剪贴板内容"""
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.hotkey('ctrl', 'v')
        self._random_delay(0.2, 0.5)

    def copy(self):
        """复制选中内容"""
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.hotkey('ctrl', 'c')
        self._random_delay(0.2, 0.5)

    def press(self, key: str):
        """按键带随机延迟"""
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.press(key)
        self._random_delay(0.2, 0.5)

    def hotkey(self, *keys):
        """组合键带随机延迟"""
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.hotkey(*keys)
        self._random_delay(0.2, 0.5)

    def move_to(self, x: int, y: int):
        """移动鼠标（人性化）"""
        self._human_move_to(x, y)

    def scroll(self, clicks: int, x: int = None, y: int = None):
        """滚动鼠标（正数向上，负数向下）"""
        if x is not None and y is not None:
            self._human_move_to(x, y)
            time.sleep(random.uniform(0.1, 0.3))
        pyautogui.scroll(clicks)
        self._random_delay()

    def paste_file(self, file_path: str):
        """将文件路径写入剪贴板（CF_HDROP 格式），然后 Ctrl+V 粘贴"""
        p = Path(file_path).resolve()
        if not p.exists():
            print(f"[操作] 文件不存在: {p}")
            return False

        # 构造 DROPFILES 结构 + 宽字符文件路径 + 双 null 结尾
        path_str = str(p)
        # DROPFILES: offset(4) + pt.x(4) + pt.y(4) + fNC(4) + fWide(4) = 20 bytes
        fmt = 'IIIii'
        offset = struct.calcsize(fmt)
        data = struct.pack(fmt, offset, 0, 0, 0, 1)  # fWide=1 表示 Unicode
        data += path_str.encode('utf-16-le')
        data += b'\x00\x00'  # 路径结尾 null
        data += b'\x00\x00'  # 列表结尾 null

        win32clipboard.OpenClipboard()
        try:
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(
                win32clipboard.CF_HDROP, data)
        finally:
            win32clipboard.CloseClipboard()

        time.sleep(random.uniform(0.1, 0.3))
        pyautogui.hotkey('ctrl', 'v')
        self._random_delay(0.5, 1.0)
        return True
