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
        self._scale_cache = None  # 首次多尺度匹配后缓存最佳缩放比例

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
        首次调用：多尺度匹配探测最佳缩放比例并缓存。
        后续调用：直接用缓存比例，只做一次匹配。
        """
        image_bytes, img_size, vscreen = self.window.capture_screen(max_width=9999)
        vx, vy, vw, vh = vscreen

        img_arr = np.frombuffer(image_bytes, np.uint8)
        screenshot = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)

        tpl_path = str(TEMPLATE_DIR / template_name)
        template = cv2.imread(tpl_path, cv2.IMREAD_COLOR)
        if template is None:
            print(f"[模板匹配] 找不到模板文件: {tpl_path}")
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
                print(f"[模板匹配] 缩放比例已锁定: {best_scale}x")
            img_cx = best_loc[0] + best_tw // 2
            img_cy = best_loc[1] + best_th // 2
            screen_x = vx + int(img_cx / sw * vw)
            screen_y = vy + int(img_cy / sh * vh)
            print(f"[模板匹配] {template_name}: score={best_val:.3f}, "
                  f"screen=({screen_x},{screen_y})")
            return screen_x, screen_y

        # 缓存比例匹配失败，回退多尺度重新探测
        if self._scale_cache is not None:
            print(f"[模板匹配] 缓存比例 {self._scale_cache}x 失败，重新探测")
            self._scale_cache = None
            return self._find_template_screen(template_name, threshold)

        print(f"[模板匹配] {template_name}: 未找到 (best={best_val:.3f})")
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
