"""Step3: 自动拉群 + 发送话术流程（OpenCV 模板匹配）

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
import cv2
import numpy as np
from pathlib import Path

# 复用 Step1 的模块
sys.path.insert(0, str(Path(__file__).parent.parent / "step1"))
from window import WindowManager
from actions import Actions

# 模板目录：frozen 模式下用 _MEIPASS 定位打包资源
if getattr(sys, 'frozen', False):
    TEMPLATE_DIR = Path(sys._MEIPASS) / "step3" / "templates"
else:
    TEMPLATE_DIR = Path(__file__).parent / "templates"


class GroupFlow:
    """企业微信拉群流程（模板匹配版）"""

    def __init__(self, config: dict):
        self.config = config
        self.window = WindowManager(config)
        self.actions = Actions(config)

        anti_cfg = config.get('anti_detection', {})
        self.think_delay = anti_cfg.get('think_delay', [1.0, 3.0])

        group_cfg = config.get('group', {})
        self.fixed_members = group_cfg.get('fixed_members', [])
        self._scale_cache = None

        # 发送话术配置
        msg_cfg = config.get('message', {})
        self.send_file = msg_cfg.get('file', '')
        self.stopped = False

    def _think(self, min_sec: float = None, max_sec: float = None):
        if min_sec is None:
            min_sec = self.think_delay[0]
        if max_sec is None:
            max_sec = self.think_delay[1]
        time.sleep(random.uniform(min_sec, max_sec))

    def _find_template(self, template_name: str, threshold: float = 0.6):
        """多尺度模板匹配，返回屏幕坐标 (x, y)"""
        image_bytes, img_size, vscreen = self.window.capture_screen(max_width=9999)
        vx, vy, vw, vh = vscreen

        img_arr = np.frombuffer(image_bytes, np.uint8)
        screenshot = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)

        tpl_path = TEMPLATE_DIR / template_name
        if not tpl_path.exists():
            print(f"[模板] 找不到模板文件: {tpl_path}")
            return None
        # cv2.imread 不支持中文路径，用 imdecode 替代
        tpl_bytes = np.fromfile(str(tpl_path), dtype=np.uint8)
        template = cv2.imdecode(tpl_bytes, cv2.IMREAD_COLOR)
        if template is None:
            print(f"[模板] 模板文件损坏: {tpl_path}")
            return None

        sh, sw = screenshot.shape[:2]

        if self._scale_cache is not None:
            scales = [self._scale_cache]
        else:
            scales = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]

        best_val, best_loc, best_tw, best_th, best_scale = 0, None, 0, 0, 1.0

        for s in scales:
            tpl = cv2.resize(template, None, fx=s, fy=s)
            th, tw = tpl.shape[:2]
            if th > sh or tw > sw:
                continue
            result = cv2.matchTemplate(screenshot, tpl, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)
            if max_val > best_val:
                best_val = max_val
                best_loc = max_loc
                best_tw, best_th = tw, th
                best_scale = s

        if best_val >= threshold:
            if self._scale_cache is None:
                self._scale_cache = best_scale
                print(f"[模板] 缩放比例已锁定: {best_scale}x")
            img_cx = best_loc[0] + best_tw // 2
            img_cy = best_loc[1] + best_th // 2
            screen_x = vx + int(img_cx / sw * vw)
            screen_y = vy + int(img_cy / sh * vh)
            print(f"[模板] {template_name}: score={best_val:.3f}, "
                  f"screen=({screen_x},{screen_y})")
            return screen_x, screen_y

        if self._scale_cache is not None:
            print(f"[模板] 缓存比例 {self._scale_cache}x 失败，重新探测")
            self._scale_cache = None
            return self._find_template(template_name, threshold)

        print(f"[模板] {template_name}: 未找到 (best={best_val:.3f})")
        return None

    def _click_template(self, template_name: str, fail_msg: str = None,
                        threshold: float = 0.6) -> bool:
        coords = self._find_template(template_name, threshold)
        if not coords:
            if fail_msg:
                print(fail_msg)
            return False
        self.actions.click(*coords)
        return True

    # ========== 拉群流程 ==========

    def create_group(self, friend_name: str, message_text: str = '',
                     send_file: str = '') -> bool:
        """拉群 + 发送话术流程"""
        print(f"[拉群] 开始为 {friend_name} 建群")

        if not self.window.is_visible():
            print("[拉群] 企业微信窗口不可见，请手动切到前台")
            return False
        self._think(1.0, 2.0)

        # 步骤1：点击搜索框
        if self.stopped:
            print("[拉群] 已中断"); return False
        if not self._click_template("btn_search.png",
                                    "[拉群] 找不到搜索框"):
            return False
        self._think(0.5, 1.0)

        # 步骤2：输入好友名称
        if self.stopped:
            print("[拉群] 已中断"); return False
        self.actions.type_chinese(friend_name)
        self._think(1.5, 2.5)

        # 步骤3：按 Enter 进入聊天窗口
        if self.stopped:
            print("[拉群] 已中断"); return False
        print(f"[拉群] 按 Enter 进入搜索结果: {friend_name}")
        self.actions.press('enter')
        self._think(2.0, 3.5)

        # 步骤4：点击"邀请入群"图标
        if self.stopped:
            print("[拉群] 已中断"); return False
        if not self._click_template("btn_invite.png",
                                    "[拉群] 找不到邀请入群按钮"):
            return False
        self._think(3.0, 4.0)

        # 步骤5：搜索并勾选固定成员
        for member in self.fixed_members:
            if self.stopped:
                print("[拉群] 已中断"); return False
            if not self._select_member(member):
                print(f"[拉群] 选择成员失败: {member}")
                self.actions.press('escape')
                return False

        # 步骤6：点击"完成"
        if self.stopped:
            print("[拉群] 已中断"); return False
        if not self._click_template("btn_confirm.png",
                                    "[拉群] 找不到完成按钮"):
            return False

        print(f"[拉群] 建群成功: {friend_name} + {self.fixed_members}")

        # ========== 发送话术 ==========
        self._think(4.0, 5.0)  # 等待建群完成（建群会卡2秒左右）

        if message_text:
            self._send_message(message_text)

        file_to_send = send_file or self.send_file
        if file_to_send:
            self._send_file(file_to_send)

        return True

    def _select_member(self, member_name: str) -> bool:
        """在弹窗中搜索并勾选成员"""
        print(f"[拉群] 搜索成员: {member_name}")
        # 弹窗打开后搜索框已有焦点，直接输入
        self.actions.type_chinese(member_name)
        self._think(1.5, 2.5)

        # 搜索结果出来后，按 Enter 勾选第一个结果
        print(f"[拉群] 按 Enter 勾选: {member_name}")
        self.actions.press('enter')
        self._think(0.5, 1.0)

        # 清空搜索框（为下一个成员准备）
        self.actions.hotkey('ctrl', 'a')
        self.actions.press('delete')
        self._think(0.3, 0.5)

        return True

    # ========== 发送话术 ==========

    def _send_message(self, text: str) -> bool:
        """在当前聊天窗口发送文字消息（建群后输入框默认有焦点）"""
        print(f"[话术] 发送文字: {text[:30]}...")
        self.actions.type_chinese(text)
        self._think(0.3, 0.5)
        self.actions.press('enter')
        print("[话术] 文字发送完成")
        self._think(1.0, 2.0)
        return True

    def _send_file(self, file_path: str) -> bool:
        """在当前聊天窗口发送文件"""
        file_p = Path(file_path).resolve()
        if not file_p.exists():
            print(f"[话术] 文件不存在: {file_p}")
            return False

        print(f"[话术] 发送文件: {file_p.name}")
        ok = self.actions.paste_file(str(file_p))
        if not ok:
            return False
        self._think(1.5, 2.5)  # 等待文件预览加载
        self.actions.press('enter')  # 确认发送
        print("[话术] 文件发送完成")
        self._think(1.0, 2.0)
        return True
