"""业务流程模块 - Step1 UIA 版本：基于 pywinauto 的控件定位"""
import sys
import random
import time
import ctypes
import win32gui
import win32con
import win32api
from pathlib import Path

from pywinauto import Application


class WeComFlowUIA:
    """企业微信业务流程（UIA 控件定位版）"""

    def __init__(self, config: dict):
        self.config = config

        # 反风控配置
        anti_cfg = config.get('anti_detection', {})
        self.think_delay = anti_cfg.get('think_delay', [1.0, 3.0])
        self.click_delay = anti_cfg.get('click_delay', [0.3, 1.0])
        self.type_delay = anti_cfg.get('type_delay', [0.05, 0.2])
        self.mouse_move_duration = anti_cfg.get('mouse_move_duration', [0.2, 0.5])
        self.mouse_offset = anti_cfg.get('mouse_offset', 3)
        self.bezier_mouse = anti_cfg.get('bezier_mouse', True)
        self.stopped = False  # 外部可设置，中断当前流程
        self.last_error = ''  # 最后一次错误信息

        # UIA 连接缓存
        self._app = None
        self._main_win = None

    def _think(self, min_sec: float = None, max_sec: float = None):
        """模拟人类思考时间"""
        if min_sec is None:
            min_sec = self.think_delay[0]
        if max_sec is None:
            max_sec = self.think_delay[1]
        time.sleep(random.uniform(min_sec, max_sec))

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
        user32 = ctypes.windll.user32
        # 获取当前鼠标位置
        class POINT(ctypes.Structure):
            _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]
        pt = POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        start_x, start_y = pt.x, pt.y

        if not self.bezier_mouse:
            # 直接移动
            user32.SetCursorPos(x, y)
            time.sleep(random.uniform(*self.mouse_move_duration))
            return

        # 生成控制点（轻微弯曲的路径）
        ctrl_x = (start_x + x) // 2 + random.randint(-50, 50)
        ctrl_y = (start_y + y) // 2 + random.randint(-30, 30)

        # 分步移动（贝塞尔曲线）
        steps = random.randint(10, 20)
        for i in range(steps + 1):
            t = i / steps
            px = int((1-t)**2 * start_x + 2*(1-t)*t * ctrl_x + t**2 * x)
            py = int((1-t)**2 * start_y + 2*(1-t)*t * ctrl_y + t**2 * y)
            user32.SetCursorPos(px, py)
            time.sleep(random.uniform(0.01, 0.03))

    def _human_click(self, x: int, y: int):
        """模拟人类点击：移动鼠标 -> 短暂停顿 -> 点击"""
        user32 = ctypes.windll.user32
        target_x, target_y = self._add_offset(x, y)
        self._human_move_to(target_x, target_y)
        time.sleep(random.uniform(0.05, 0.15))
        user32.mouse_event(2, 0, 0, 0, 0)  # left down
        time.sleep(random.uniform(0.05, 0.1))
        user32.mouse_event(4, 0, 0, 0, 0)  # left up
        self._random_delay()

    def _human_type(self, text: str):
        """模拟人类输入：逐字符输入，随机间隔"""
        for char in text:
            # 用 pywinauto 的 send_keys 发送单字符
            win32api.keybd_event(ord(char.upper()), 0, 0, 0)
            win32api.keybd_event(ord(char.upper()), 0, win32con.KEYEVENTF_KEYUP, 0)
            time.sleep(random.uniform(*self.type_delay))

    def _activate_window(self, hwnd: int) -> bool:
        """激活窗口并触发 UIA 控件树暴露

        关键发现：企业微信采用"按需暴露"机制，
        必须对窗口执行点击操作才能触发 UIA 控件树构建。
        """
        user32 = ctypes.windll.user32

        # 还原并置顶窗口
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        time.sleep(0.2)
        user32.BringWindowToTop(hwnd)
        time.sleep(0.2)

        # 模拟 Alt 键让 SetForegroundWindow 工作
        user32.keybd_event(0x12, 0, 0, 0)  # Alt down
        user32.keybd_event(0x12, 0, 2, 0)  # Alt up
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.3)

        # 点击窗口内部（关键步骤！触发 UIA 控件树暴露）
        rect = win32gui.GetWindowRect(hwnd)
        cx = (rect[0] + rect[2]) // 2
        cy = (rect[1] + rect[3]) // 2
        user32.SetCursorPos(cx, cy)
        time.sleep(0.1)
        user32.mouse_event(2, 0, 0, 0, 0)  # left down
        time.sleep(0.05)
        user32.mouse_event(4, 0, 0, 0, 0)  # left up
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
            self.last_error = "未找到企业微信窗口"
            return False

        # 激活窗口并触发控件树暴露
        self._activate_window(hwnd)

        # 连接 UIA
        try:
            self._app = Application(backend='uia').connect(handle=hwnd)
            self._main_win = self._app.window(handle=hwnd)

            # 统计控件树暴露数量
            control_count = sum(1 for c in self._main_win.iter_descendants()
                               if c.element_info.name)
            print(f"[UIA] 连接企业微信成功: hwnd={hwnd}, 控件数={control_count}")

            if control_count < 10:
                print(f"[UIA] 警告: 控件树未完全暴露 (仅{control_count}个)，操作可能失败")
                print(f"[UIA] 提示: 请手动点击企业微信窗口或使用影刀捕获元素后重试")

            return True
        except Exception as e:
            print(f"[UIA] 连接失败: {e}")
            self.last_error = f"连接失败: {e}"
            return False

    def _click_control(self, title: str, control_type: str = 'TreeItem',
                       parent=None, timeout: float = 5.0) -> bool:
        """点击指定控件（使用人性化点击）

        Args:
            title: 控件名称
            control_type: 控件类型（TreeItem/Tree/Pane 等）
            parent: 父控件（默认为主窗口）
            timeout: 超时时间

        Returns:
            是否成功
        """
        if parent is None:
            parent = self._main_win

        try:
            ctrl = parent.child_window(title=title, control_type=control_type)
            ctrl.wait('visible', timeout=timeout)
            rect = ctrl.rectangle()
            print(f"[UIA] 找到 {title}: {rect}")
            # 使用人性化点击
            cx = (rect.left + rect.right) // 2
            cy = (rect.top + rect.bottom) // 2
            self._human_click(cx, cy)
            return True
        except Exception as e:
            self.last_error = f"未找到按钮: {title}"
            print(f"[UIA] 未找到控件 {title}: {e}")
            return False

    def _find_control(self, title: str, control_type: str = 'TreeItem',
                      parent=None, timeout: float = 5.0):
        """查找控件，返回控件对象或 None"""
        if parent is None:
            parent = self._main_win

        try:
            ctrl = parent.child_window(title=title, control_type=control_type)
            ctrl.wait('visible', timeout=timeout)
            return ctrl
        except:
            return None

    def _get_popup_window(self, class_name: str, timeout: float = 5.0):
        """获取弹窗

        Args:
            class_name: 窗口类名（如 SearchExternalsWnd）
            timeout: 超时时间

        Returns:
            弹窗对象或 None
        """
        start = time.time()
        while time.time() - start < timeout:
            hwnd = win32gui.FindWindow(class_name, None)
            if hwnd:
                try:
                    app = Application(backend='uia').connect(handle=hwnd)
                    win = app.window(handle=hwnd)
                    print(f"[UIA] 找到弹窗: {class_name} hwnd={hwnd}")
                    return win
                except:
                    pass
            time.sleep(0.3)

        print(f"[UIA] 弹窗超时: {class_name}")
        return None

    def _extract_nickname_from_item(self, popup_win) -> str:
        """从搜索结果中提取昵称

        控件路径: item -> main_chattext
        昵称在 legacy_properties()['Value'] 中
        """
        try:
            item = popup_win.child_window(title='item', control_type='Tree')
            chattext = item.child_window(title='main_chattext', control_type='TreeItem')

            # 从 legacy_properties 获取昵称
            wrapper = chattext.wrapper_object()
            if hasattr(wrapper, 'legacy_properties'):
                props = wrapper.legacy_properties()
                nickname = props.get('Value', '') or props.get('Description', '')
                if nickname:
                    print(f"[UIA] 提取昵称: {nickname}")
                    return nickname

            print("[UIA] 昵称字段为空")
            return ''
        except Exception as e:
            print(f"[UIA] 提取昵称失败: {e}")
            return ''

    def _close_popup(self, class_name: str):
        """关闭弹窗"""
        hwnd = win32gui.FindWindow(class_name, None)
        if hwnd:
            win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            time.sleep(0.3)

    # ========== 业务流程 ==========

    def add_friend(self, phone_or_wechat: str) -> tuple:
        """加好友流程

        Returns:
            (status, nickname)
            status: 'ok' 成功 / 'already' 已是好友 / 'fail' 失败 / 'not_found' 用户不存在
            nickname: 微信昵称（当前版本暂不提取）
        """
        print(f"[加好友] 开始添加: {phone_or_wechat}")
        self.last_error = ''  # 重置错误

        # 控件名中文映射
        CTRL_NAMES = {
            'org_op_new': '通讯录按钮',
            'search_external': '添加客户按钮',
            'searchedit': '搜索框',
            'WButton': '添加按钮',
            'ok': '发送按钮',
        }

        # 步骤1：连接主窗口
        if not self._connect_main_window():
            return 'fail', ''

        if self.stopped:
            print("[加好友] 已中断")
            return 'fail', ''

        # 步骤2：点击通讯录
        if not self._click_control('org_op_new', 'TreeItem'):
            self.last_error = f"未找到{CTRL_NAMES.get('org_op_new', 'org_op_new')}"
            print(f"[加好友] {self.last_error}")
            return 'fail', ''
        self._think(0.5, 1.0)

        if self.stopped:
            return 'fail', ''

        # 步骤3：点击"新的客户"（第一个 item）
        # 刷新窗口引用
        self._main_win = self._app.window(class_name='WeWorkWindow')
        items = list(self._main_win.descendants(title='item', control_type='Tree'))
        if not items:
            print("[加好友] 未找到列表项")
            self.last_error = "未找到列表项"
            return 'fail', ''

        # 点击第一个 item ("新的客户")
        first_item = items[0]
        try:
            rect = first_item.rectangle()
            print(f"[UIA] 第一个 item 位置: {rect}")
            cx = (rect.left + rect.right) // 2
            cy = (rect.top + rect.bottom) // 2
            self._human_click(cx, cy)
        except:
            first_item.click_input()
        print(f"[UIA] 点击第一个 item")
        self._think(2.0, 3.0)  # 等待页面加载

        if self.stopped:
            return 'fail', ''

        # 步骤4：点击"添加客户"按钮（search_external）
        self._main_win = self._app.window(class_name='WeWorkWindow')

        # 尝试多种可能的控件名和类型
        # 注意：search_external 在某些版本是 Tree，在其他版本是 TreeItem
        add_btn_candidates = [
            ('search_external', 'Tree'),
            ('search_external', 'TreeItem'),
            ('add_external', 'TreeItem'),
            ('add_btn', 'TreeItem'),
            ('btn_add', 'TreeItem'),
        ]
        clicked = False
        for name, ctype in add_btn_candidates:
            if self._click_control(name, ctype, timeout=2.0):
                clicked = True
                break

        if not clicked:
            # 扫描当前控件，帮助调试
            print("[UIA] 扫描当前控件（用于调试）:")
            try:
                for ctrl in self._main_win.iter_descendants():
                    try:
                        name = ctrl.element_info.name
                        ctype = ctrl.element_info.control_type
                        if name and ('add' in name.lower() or 'search' in name.lower() or
                                    'external' in name.lower() or '添加' in name or '搜索' in name):
                            rect = ctrl.rectangle()
                            print(f"  候选: {name} | {ctype} | {rect}")
                    except:
                        pass
            except:
                pass

            self.last_error = f"未找到{CTRL_NAMES.get('search_external', 'search_external')}"
            print(f"[加好友] {self.last_error}")
            return 'fail', ''
        self._think(1.0, 2.0)

        if self.stopped:
            return 'fail', ''

        # 步骤5：等待弹窗并输入手机号
        popup = self._get_popup_window('SearchExternalsWnd', timeout=5.0)
        if not popup:
            print("[加好友] 添加客户弹窗未出现")
            return 'fail', ''

        # 点击搜索框
        edit = self._find_control('searchedit', 'Tree', parent=popup)
        if not edit:
            print("[加好友] 未找到搜索框")
            return 'fail', ''

        edit.click_input()
        self._think(0.5, 1.0)

        # 输入手机号（逐字符，模拟人类输入）
        for char in phone_or_wechat:
            edit.type_keys(char, with_spaces=True)
            time.sleep(random.uniform(*self.type_delay))
        print(f"[UIA] 输入: {phone_or_wechat}")
        self._think(0.5, 1.0)

        # 按回车搜索
        win32api.keybd_event(win32con.VK_RETURN, 0, 0, 0)
        time.sleep(random.uniform(0.05, 0.1))
        win32api.keybd_event(win32con.VK_RETURN, 0, win32con.KEYEVENTF_KEYUP, 0)
        print("[UIA] 按下回车")
        self._think(2.0, 3.5)

        if self.stopped:
            return 'fail', ''

        # 步骤6：检查搜索结果
        popup = self._get_popup_window('SearchExternalsWnd', timeout=2.0)
        if not popup:
            print("[加好友] 弹窗已关闭")
            return 'fail', ''

        # 检查是否出现"该用户不存在"提示
        not_found = self._find_control('该用户不存在', 'Window', parent=popup, timeout=1.0)
        if not_found:
            print(f"[加好友] 用户不存在: {phone_or_wechat}")
            # 关闭提示
            ok_btn = self._find_control('WeWork_Message_Box_Button_0', 'TreeItem', parent=popup, timeout=1.0)
            if ok_btn:
                ok_btn.click_input()
            self._close_popup('SearchExternalsWnd')
            return 'not_found', ''

        # 查找"添加"按钮（WButton）
        add_btn = self._find_control('WButton', 'Tree', parent=popup, timeout=2.0)
        if not add_btn:
            # 可能已经是好友
            print(f"[加好友] 未找到添加按钮，可能已是好友")
            self._close_popup('SearchExternalsWnd')
            return 'already', ''

        # 提取昵称（可选）
        nickname = self._extract_nickname_from_item(popup)

        # 点击添加按钮（使用人性化点击）
        rect = add_btn.rectangle()
        cx = (rect.left + rect.right) // 2
        cy = (rect.top + rect.bottom) // 2
        self._human_click(cx, cy)
        print("[UIA] 点击添加按钮")
        self._think(1.0, 2.0)

        if self.stopped:
            return 'fail', nickname

        # 步骤7：检查是否出现认证信息弹窗，点击确认发送
        popup = self._get_popup_window('SearchExternalsWnd', timeout=2.0)
        if popup:
            # 查找"输入认证信息"面板中的"ok"按钮
            # 尝试多种控件类型
            ok_btn = None
            for ctype in ['TreeItem', 'Tree', 'Button']:
                ok_btn = self._find_control('ok', ctype, parent=popup, timeout=1.0)
                if ok_btn:
                    break

            if ok_btn:
                # 使用人性化点击
                rect = ok_btn.rectangle()
                cx = (rect.left + rect.right) // 2
                cy = (rect.top + rect.bottom) // 2
                self._human_click(cx, cy)
                print("[UIA] 点击发送")
                self._think(1.0, 2.0)
            else:
                print("[UIA] 警告: 未找到发送按钮(ok)，尝试扫描...")
                # 扫描弹窗内所有控件
                try:
                    for ctrl in popup.iter_descendants():
                        try:
                            name = ctrl.element_info.name
                            ctype = ctrl.element_info.control_type
                            if name and ('ok' in name.lower() or '发送' in name or 'send' in name.lower()):
                                rect = ctrl.rectangle()
                                print(f"  候选: {name} | {ctype} | {rect}")
                        except:
                            pass
                except:
                    pass

        print(f"[加好友] 已发送好友申请: {phone_or_wechat}")
        return 'ok', nickname

    def close_popups(self):
        """关闭所有可能的弹窗"""
        popups = ['SearchExternalsWnd']
        for cls in popups:
            self._close_popup(cls)
