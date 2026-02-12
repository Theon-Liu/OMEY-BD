"""业务流程模块 - Step1: OpenCV 模板匹配方案"""
import random
import time
import cv2
import numpy as np
from pathlib import Path

from window import WindowManager
from actions import Actions

# 模板目录
TEMPLATE_DIR = Path(__file__).parent / "templates"


class WeComFlow:
    """企业微信业务流程（模板匹配版）"""

    def __init__(self, config: dict):
        self.config = config
        self.window = WindowManager(config)
        self.actions = Actions(config)

        # 反风控配置
        anti_cfg = config.get('anti_detection', {})
        self.think_delay = anti_cfg.get('think_delay', [1.0, 3.0])

    def _think(self, min_sec: float = None, max_sec: float = None):
        """模拟人类思考时间"""
        if min_sec is None:
            min_sec = self.think_delay[0]
        if max_sec is None:
            max_sec = self.think_delay[1]
        time.sleep(random.uniform(min_sec, max_sec))

    def _find_template_screen(self, template_name: str, threshold: float = 0.8) -> tuple:
        """
        在屏幕截图中查找模板，返回屏幕坐标 (screen_x, screen_y)。
        截取企业微信所在显示器，用 OpenCV 模板匹配定位。
        """
        image_bytes, img_size, vscreen = self.window.capture_screen(max_width=9999)
        vx, vy, vw, vh = vscreen

        img_arr = np.frombuffer(image_bytes, np.uint8)
        screenshot = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)

        tpl_path = str(TEMPLATE_DIR / template_name)
        template = cv2.imread(tpl_path, cv2.IMREAD_COLOR)

        result = cv2.matchTemplate(screenshot, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        th, tw = template.shape[:2]
        if max_val >= threshold:
            img_cx = max_loc[0] + tw // 2
            img_cy = max_loc[1] + th // 2
            sh = screenshot.shape
            screen_x = vx + int(img_cx / sh[1] * vw)
            screen_y = vy + int(img_cy / sh[0] * vh)
            print(f"[模板匹配] {template_name}: score={max_val:.3f}, "
                  f"img=({img_cx},{img_cy}) -> screen=({screen_x},{screen_y})")
            return screen_x, screen_y

        print(f"[模板匹配] {template_name}: 未找到 (best={max_val:.3f})")
        return None

    def _click_template_screen(self, template_name: str, fail_msg: str = None,
                               threshold: float = 0.8) -> bool:
        """模板匹配 -> 点击屏幕坐标"""
        coords = self._find_template_screen(template_name, threshold)
        if not coords:
            if fail_msg:
                print(fail_msg)
            return False
        self.actions.click(*coords)
        return True

    # ========== 业务流程 ==========

    def add_friend(self, phone_or_wechat: str) -> bool:
        """
        加好友流程（7 步模板匹配）
        1. 点击通讯录
        2. 点击"新的客户"
        3. 点击"⊕ 添加"按钮
        4. 点击弹窗搜索输入框
        5. 输入手机号 + Enter
        6. 点击"添加为联系人"
        7. 点击"发送"
        """
        print(f"[加好友] 开始添加: {phone_or_wechat}")

        # 确保窗口可见
        self.window.bring_to_front()
        self._think(0.3, 0.5)

        # 步骤1：点击通讯录
        if not self._click_template_screen("btn_contacts.png",
                                           "[加好友] 无法识别通讯录按钮"):
            return False
        self._think(1.0, 2.0)

        # 步骤2：点击"新的客户"
        if not self._click_template_screen("btn_new_customer.png",
                                           "[加好友] 无法识别'新的客户'选项"):
            return False
        self._think(0.8, 1.5)

        # 步骤3：点击"⊕ 添加"（阈值降低，模板较宽）
        if not self._click_template_screen("btn_add.png",
                                           "[加好友] 无法识别添加按钮",
                                           threshold=0.4):
            return False
        self._think(1.5, 2.5)

        # 步骤4：点击弹窗搜索输入框
        if not self._click_template_screen("btn_search_input.png",
                                           "[加好友] 无法识别弹窗搜索框"):
            return False
        self._think(0.3, 0.5)

        # 步骤5：输入手机号
        self.actions.type_text(phone_or_wechat)
        self._think(0.2, 0.5)
        self.actions.press('enter')
        self._think(1.5, 3.0)

        # 步骤6：点击"添加为联系人"
        if not self._click_template_screen("btn_add_contact.png",
                                           f"[加好友] 未找到联系人: {phone_or_wechat}",
                                           threshold=0.4):
            return False
        self._think(0.5, 1.5)

        # 步骤7：点击"发送"
        if not self._click_template_screen("btn_send.png",
                                           "[加好友] 无法识别发送按钮"):
            return False

        print(f"[加好友] 已发送好友申请: {phone_or_wechat}")
        return True
