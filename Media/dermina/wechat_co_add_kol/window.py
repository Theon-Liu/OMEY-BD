"""窗口管理模块"""
import ctypes
import ctypes.wintypes as wintypes


class WindowManager:
    """企业微信窗口管理"""

    def __init__(self, config: dict):
        wecom_cfg = config.get('wecom', {})
        self.window_title = wecom_cfg.get('window_title', '企业微信')
        self.hwnd = None

    def find_window(self) -> int:
        """查找企业微信窗口句柄"""
        FindWindowW = ctypes.windll.user32.FindWindowW
        hwnd = FindWindowW(None, self.window_title)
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

    def bring_to_front(self):
        """将窗口置顶"""
        if not self.hwnd:
            self.find_window()
        if self.hwnd:
            ctypes.windll.user32.SetForegroundWindow(self.hwnd)
            ctypes.windll.user32.ShowWindow(self.hwnd, 9)  # SW_RESTORE

    def is_visible(self) -> bool:
        """检查窗口是否可见"""
        if not self.hwnd:
            self.find_window()
        if self.hwnd:
            return ctypes.windll.user32.IsWindowVisible(self.hwnd)
        return False
