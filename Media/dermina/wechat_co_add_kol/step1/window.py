"""窗口管理模块"""
import io
import time
import ctypes
import ctypes.wintypes as wintypes
import mss
import win32gui
import win32ui
from PIL import Image

# 设置 DPI 感知，确保坐标系统一致
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()


class WindowManager:
    """企业微信窗口管理"""

    def __init__(self, config: dict):
        wecom_cfg = config.get('wecom', {})
        anti_cfg = config.get('anti_detection', {})

        self.window_title = wecom_cfg.get('window_title', '企业微信')
        self.hwnd = None

        # 截图节流配置
        self._min_screenshot_interval = anti_cfg.get('min_screenshot_interval', 2.0)
        self._last_capture_time = 0
        self._capture_cache = None

    def find_window(self) -> int:
        """查找企业微信窗口句柄"""
        hwnd = ctypes.windll.user32.FindWindowW(None, self.window_title)
        if hwnd:
            self.hwnd = hwnd
        return hwnd

    def get_window_rect(self) -> tuple:
        """获取窗口位置 (left, top, right, bottom)"""
        if not self.hwnd:
            self.find_window()
        if not self.hwnd:
            return None
        rect = wintypes.RECT()
        ctypes.windll.user32.GetWindowRect(self.hwnd, ctypes.byref(rect))
        return (rect.left, rect.top, rect.right, rect.bottom)

    def get_window_size(self) -> tuple:
        """获取窗口宽高"""
        r = self.get_window_rect()
        if r:
            return (r[2] - r[0], r[3] - r[1])
        return None

    def bring_to_front(self):
        """将窗口置顶"""
        if not self.hwnd:
            self.find_window()
        if self.hwnd:
            ctypes.windll.user32.ShowWindow(self.hwnd, 9)
            ctypes.windll.user32.SetForegroundWindow(self.hwnd)

    def is_visible(self) -> bool:
        """检查窗口是否可见"""
        if not self.hwnd:
            self.find_window()
        if self.hwnd:
            return ctypes.windll.user32.IsWindowVisible(self.hwnd)
        return False

    def _find_window_monitor(self, sct) -> dict:
        """找到企业微信窗口所在的显示器，找不到则返回全屏"""
        if not self.hwnd:
            self.find_window()
        if self.hwnd:
            rect = wintypes.RECT()
            ctypes.windll.user32.GetWindowRect(self.hwnd, ctypes.byref(rect))
            cx = (rect.left + rect.right) // 2
            cy = (rect.top + rect.bottom) // 2
            # monitors[1:] 是各个独立显示器
            for m in sct.monitors[1:]:
                if (m['left'] <= cx < m['left'] + m['width']
                        and m['top'] <= cy < m['top'] + m['height']):
                    return m
        return sct.monitors[0]

    def capture_screen(self, max_width: int = 1200) -> tuple:
        """
        截取企业微信所在显示器（而非全屏），能捕获弹窗、对话框等
        返回 (JPEG 字节, 缩放后图片尺寸, 显示器区域信息)
        显示器区域信息: (left, top, width, height) 单位为物理像素
        """
        with mss.mss() as sct:
            monitor = self._find_window_monitor(sct)
            left = monitor['left']
            top = monitor['top']
            width = monitor['width']
            height = monitor['height']

            screenshot = sct.grab(monitor)
            img = Image.frombytes('RGB', screenshot.size, screenshot.bgra, 'raw', 'BGRX')

        orig_w, orig_h = img.size
        if orig_w > max_width:
            scale = max_width / orig_w
            new_w = int(orig_w * scale)
            new_h = int(orig_h * scale)
            img = img.resize((new_w, new_h), Image.LANCZOS)
        else:
            new_w, new_h = orig_w, orig_h

        buf = io.BytesIO()
        img.save(buf, format='JPEG', quality=80)
        return buf.getvalue(), (new_w, new_h), (left, top, width, height)

    def capture(self, max_width: int = 800, force: bool = False) -> tuple:
        """
        后台截取窗口图片（PrintWindow API）
        返回 (JPEG 字节, 缩放比例)
        force=True 时忽略缓存
        """
        now = time.time()
        if (not force and self._capture_cache
                and (now - self._last_capture_time) < self._min_screenshot_interval):
            return self._capture_cache
        if not self.hwnd:
            self.find_window()
        if not self.hwnd:
            raise RuntimeError("找不到企业微信窗口")

        rect = win32gui.GetWindowRect(self.hwnd)
        w = rect[2] - rect[0]
        h = rect[3] - rect[1]

        hwndDC = win32gui.GetWindowDC(self.hwnd)
        mfcDC = win32ui.CreateDCFromHandle(hwndDC)
        saveDC = mfcDC.CreateCompatibleDC()

        bitmap = win32ui.CreateBitmap()
        bitmap.CreateCompatibleBitmap(mfcDC, w, h)
        saveDC.SelectObject(bitmap)

        ctypes.windll.user32.PrintWindow(self.hwnd, saveDC.GetSafeHdc(), 2)

        bmpinfo = bitmap.GetInfo()
        bmpstr = bitmap.GetBitmapBits(True)
        img = Image.frombuffer(
            'RGB',
            (bmpinfo['bmWidth'], bmpinfo['bmHeight']),
            bmpstr, 'raw', 'BGRX', 0, 1
        )

        win32gui.DeleteObject(bitmap.GetHandle())
        saveDC.DeleteDC()
        mfcDC.DeleteDC()
        win32gui.ReleaseDC(self.hwnd, hwndDC)

        scale_ratio = 1.0
        if w > max_width:
            scale_ratio = max_width / w
            img = img.resize(
                (int(w * scale_ratio), int(h * scale_ratio)),
                Image.LANCZOS
            )

        buf = io.BytesIO()
        img.save(buf, format='JPEG', quality=80)
        result = (buf.getvalue(), scale_ratio)

        self._last_capture_time = time.time()
        self._capture_cache = result
        return result
