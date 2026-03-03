"""Step3 UIA 版本：基于 pywinauto 的企业微信拉群+发话术流程

流程：
1. 点击搜索框，输入新好友名称
2. 按 Enter 进入聊天窗口
3. 点击右上角"邀请入群"图标
4. 直接输入固定成员名称 → 勾选 checkbox
5. 点击"完成"建群
6. 发送话术文字 + 文件
"""
import sys
import random
import time
import ctypes
import win32gui
import win32con
import win32api
from pathlib import Path

from pywinauto import Application


class GroupFlowUIA:
    """企业微信拉群流程（UIA 控件定位版）"""

    def __init__(self, config: dict):
        self.config = config

        anti_cfg = config.get('anti_detection', {})
        self.think_delay = anti_cfg.get('think_delay', [1.0, 3.0])

        group_cfg = config.get('group', {})
        self.fixed_members = group_cfg.get('fixed_members', [])

        msg_cfg = config.get('message', {})
        self.send_file = msg_cfg.get('file', '')
        self.stopped = False

        # UIA 连接缓存
        self._app = None
        self._main_win = None

    def _think(self, min_sec: float = None, max_sec: float = None):
        if min_sec is None:
            min_sec = self.think_delay[0]
        if max_sec is None:
            max_sec = self.think_delay[1]
        time.sleep(random.uniform(min_sec, max_sec))

    def _activate_window(self, hwnd: int) -> bool:
        """激活窗口并触发 UIA 控件树暴露"""
        user32 = ctypes.windll.user32

        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        time.sleep(0.2)
        user32.BringWindowToTop(hwnd)
        time.sleep(0.2)

        user32.keybd_event(0x12, 0, 0, 0)  # Alt down
        user32.keybd_event(0x12, 0, 2, 0)  # Alt up
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.3)

        # 点击窗口内部触发 UIA 暴露
        rect = win32gui.GetWindowRect(hwnd)
        cx = (rect[0] + rect[2]) // 2
        cy = (rect[1] + rect[3]) // 2
        user32.SetCursorPos(cx, cy)
        time.sleep(0.1)
        user32.mouse_event(2, 0, 0, 0, 0)
        time.sleep(0.05)
        user32.mouse_event(4, 0, 0, 0, 0)
        time.sleep(0.5)

        return True

    def _connect_main_window(self) -> bool:
        """连接企业微信主窗口"""
        hwnd = win32gui.FindWindow('WeWorkWindow', None)
        if not hwnd:
            print("[UIA] 未找到企业微信窗口")
            print("[UIA] 请确保：")
            print("[UIA]   1. 企业微信已经启动")
            print("[UIA]   2. 企业微信已经登录")
            print("[UIA]   3. 企业微信窗口没有被最小化")
            return False

        self._activate_window(hwnd)

        try:
            self._app = Application(backend='uia').connect(handle=hwnd)
            self._main_win = self._app.window(handle=hwnd)
            print(f"[UIA] 连接企业微信成功: {hwnd}")
            return True
        except Exception as e:
            print(f"[UIA] 连接失败: {e}")
            return False

    def _click_control(self, title: str, control_type: str = 'TreeItem',
                       parent=None, timeout: float = 5.0) -> bool:
        """点击指定控件"""
        if parent is None:
            parent = self._main_win

        try:
            ctrl = parent.child_window(title=title, control_type=control_type)
            ctrl.wait('visible', timeout=timeout)
            rect = ctrl.rectangle()
            print(f"[UIA] 找到 {title}: {rect}")
            ctrl.click_input()
            return True
        except Exception as e:
            print(f"[UIA] 未找到控件 {title}: {e}")
            return False

    def _find_control(self, title: str, control_type: str = 'TreeItem',
                      parent=None, timeout: float = 5.0):
        """查找控件"""
        if parent is None:
            parent = self._main_win

        try:
            ctrl = parent.child_window(title=title, control_type=control_type)
            ctrl.wait('visible', timeout=timeout)
            return ctrl
        except:
            return None

    def _get_popup_window(self, class_name: str, timeout: float = 5.0):
        """获取弹窗并激活控件树"""
        start = time.time()
        while time.time() - start < timeout:
            hwnd = win32gui.FindWindow(class_name, None)
            if hwnd:
                try:
                    # 激活窗口触发控件树暴露
                    self._activate_window(hwnd)

                    app = Application(backend='uia').connect(handle=hwnd)
                    win = app.window(handle=hwnd)
                    print(f"[UIA] 找到弹窗: {class_name} hwnd={hwnd}")
                    return win
                except Exception as e:
                    print(f"[UIA] 连接弹窗失败: {e}")
            time.sleep(0.3)

        print(f"[UIA] 弹窗超时: {class_name}")
        print(f"[UIA] 提示：请确保弹窗已打开，如未找到请尝试手动点击一下弹窗")
        return None

    def _type_text(self, text: str, use_clipboard: bool = True):
        """输入文本

        use_clipboard=True 时用剪贴板粘贴（支持中文）
        """
        if use_clipboard:
            import pyperclip
            pyperclip.copy(text)
            win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
            win32api.keybd_event(0x56, 0, 0, 0)  # V
            win32api.keybd_event(0x56, 0, win32con.KEYEVENTF_KEYUP, 0)
            win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
        else:
            # ASCII 直接发送
            for char in text:
                win32api.keybd_event(ord(char.upper()), 0, 0, 0)
                win32api.keybd_event(ord(char.upper()), 0, win32con.KEYEVENTF_KEYUP, 0)
                time.sleep(0.05)

    def _press_key(self, key: str):
        """按键"""
        key_map = {
            'enter': win32con.VK_RETURN,
            'escape': win32con.VK_ESCAPE,
            'tab': win32con.VK_TAB,
            'delete': win32con.VK_DELETE,
        }
        vk = key_map.get(key.lower(), 0)
        if vk:
            win32api.keybd_event(vk, 0, 0, 0)
            win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)

    def _hotkey(self, *keys):
        """组合键"""
        key_map = {
            'ctrl': win32con.VK_CONTROL,
            'alt': win32con.VK_MENU,
            'shift': win32con.VK_SHIFT,
            'a': 0x41,
            'c': 0x43,
            'v': 0x56,
            'x': 0x58,
        }
        # 按下所有键
        for k in keys:
            k_lower = k.lower()
            if k_lower in key_map:
                vk = key_map[k_lower]
            elif len(k) == 1:
                vk = ord(k.upper())
            else:
                print(f"[UIA] 警告：未知按键 {k}")
                continue
            win32api.keybd_event(vk, 0, 0, 0)
        # 释放所有键（逆序）
        for k in reversed(keys):
            k_lower = k.lower()
            if k_lower in key_map:
                vk = key_map[k_lower]
            elif len(k) == 1:
                vk = ord(k.upper())
            else:
                continue
            win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)

    # ========== 拉群流程 ==========

    def create_group(self, friend_name: str, message_text: str = '',
                     send_file: str = '') -> bool:
        """拉群 + 发送话术流程

        注意：此方法中的控件名需要根据实际测试补充。
        目前基于 step1 的经验编写，可能需要调整。
        """
        print(f"[拉群] 开始为 {friend_name} 建群")

        # 步骤1：连接主窗口
        if not self._connect_main_window():
            return False

        if self.stopped:
            print("[拉群] 已中断")
            return False

        # 步骤2：点击消息按钮切换到消息页
        # 控件名：con_op
        if not self._click_control('con_op', 'TreeItem'):
            print("[拉群] 无法切换到消息页")
            return False
        self._think(0.5, 1.0)

        # 步骤3：点击搜索框
        # 控件名：searchedit 或 frame_search_layout
        self._main_win = self._app.window(class_name='WeWorkWindow')
        search = self._find_control('searchedit', 'Tree')
        if not search:
            search = self._find_control('frame_search_layout', 'Tree')
        if not search:
            print("[拉群] 找不到搜索框")
            return False
        search.click_input()
        self._think(0.3, 0.5)

        # 步骤4：输入好友名称并搜索
        if self.stopped:
            return False
        self._type_text(friend_name)
        self._think(1.5, 2.5)

        # 步骤5：按 Enter 进入聊天
        self._press_key('enter')
        print(f"[拉群] 进入聊天: {friend_name}")
        self._think(2.0, 3.0)

        if self.stopped:
            return False

        # 步骤6：点击邀请入群按钮（右上角 add_user_button）
        self._main_win = self._app.window(class_name='WeWorkWindow')
        # 尝试点击 add_user_button（Tree 类型）
        if not self._click_control('add_user_button', 'Tree', timeout=3.0):
            print("[拉群] 找不到邀请入群按钮 (add_user_button)")
            return False

        self._think(3.0, 4.0)

        if self.stopped:
            return False

        # 步骤7：选择固定成员
        # 弹窗可能是独立窗口，需要查找
        # 控件名待测试
        for member in self.fixed_members:
            if self.stopped:
                return False
            if not self._select_member(member):
                print(f"[拉群] 选择成员失败: {member}")
                self._press_key('escape')
                return False

        # 步骤7：点击完成按钮（在独立弹窗中）
        if self.stopped:
            return False

        # 查找"发起群聊"弹窗
        dialog = self._get_popup_window('weWorkSelectUser', timeout=5.0)
        if not dialog:
            print("[拉群] 未找到发起群聊弹窗")
            print("[拉群] 提示：弹窗可能未打开或控件树未暴露")
            print("[拉群] 请尝试：1) 手动点击弹窗 2) 使用影刀等工具识别一次")
            return False

        # 在弹窗中查找 okbtn
        try:
            okbtn = dialog.child_window(title='okbtn', control_type='Tree')
            okbtn.wait('visible', timeout=3.0)
            rect = okbtn.rectangle()
            print(f"[UIA] 找到完成按钮 (okbtn): {rect}")
            okbtn.click_input()
            print("[拉群] 已点击完成按钮")
        except Exception as e:
            print(f"[拉群] 找不到完成按钮 (okbtn): {e}")
            print("[拉群] 提示：控件树可能未暴露，请尝试手动点击弹窗或使用影刀识别")
            # 扫描弹窗中的所有控件，帮助调试
            print("[拉群] 扫描弹窗中的按钮控件...")
            found_buttons = []
            try:
                for ctrl in dialog.descendants():
                    try:
                        name = ctrl.element_info.name
                        ctrl_type = ctrl.element_info.control_type
                        if name and ('btn' in name.lower() or 'button' in ctrl_type.lower()):
                            rect = ctrl.rectangle()
                            if rect.width() > 0 and rect.height() > 0:
                                found_buttons.append(name)
                                print(f"[拉群]   发现按钮: {name} | {ctrl_type}")
                    except:
                        pass
            except:
                pass

            if not found_buttons:
                print("[拉群] 未找到任何按钮控件，控件树可能未暴露")
            return False

        print(f"[拉群] 建群成功: {friend_name} + {self.fixed_members}")

        # ========== 发送话术 ==========
        self._think(4.0, 5.0)

        if message_text:
            self._send_message(message_text)

        file_to_send = send_file or self.send_file
        if file_to_send:
            self._send_file(file_to_send)

        return True

    def _select_member(self, member_name: str) -> bool:
        """在弹窗中搜索并勾选成员"""
        print(f"[拉群] 搜索成员: {member_name}")

        # 输入成员名称
        self._type_text(member_name)
        self._think(1.5, 2.5)

        # 按 Enter 勾选
        self._press_key('enter')
        self._think(0.5, 1.0)

        # 清空搜索框
        self._hotkey('ctrl', 'a')
        self._press_key('delete')
        self._think(0.3, 0.5)

        return True

    def _send_message(self, text: str) -> bool:
        """发送文字消息"""
        print(f"[话术] 发送文字: {text[:30]}...")
        self._type_text(text)
        self._think(0.3, 0.5)
        self._press_key('enter')
        print("[话术] 文字发送完成")
        self._think(1.0, 2.0)
        return True

    def _send_file(self, file_path: str) -> bool:
        """发送文件"""
        file_p = Path(file_path).resolve()
        if not file_p.exists():
            print(f"[话术] 文件不存在: {file_p}")
            return False

        print(f"[话术] 发送文件: {file_p.name}")

        # 用剪贴板发送文件
        import pythoncom
        import win32clipboard
        from ctypes import windll, c_void_p, sizeof, byref, memmove, Structure, c_wchar
        from ctypes.wintypes import DWORD

        class DROPFILES(Structure):
            _fields_ = [
                ('pFiles', DWORD),
                ('pt', DWORD * 2),
                ('fNC', DWORD),
                ('fWide', DWORD),
            ]

        try:
            file_str = str(file_p) + '\0\0'
            file_bytes = file_str.encode('utf-16-le')

            df = DROPFILES()
            df.pFiles = sizeof(DROPFILES)
            df.fWide = 1

            data = bytes(df) + file_bytes

            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_HDROP, data)
            win32clipboard.CloseClipboard()

            # 粘贴
            self._hotkey('ctrl', 'v')
            self._think(1.5, 2.5)
            self._press_key('enter')
            print("[话术] 文件发送完成")
            self._think(1.0, 2.0)
            return True

        except Exception as e:
            print(f"[话术] 文件发送失败: {e}")
            return False
