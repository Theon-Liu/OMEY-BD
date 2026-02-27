"""业务流程模块 - Step1: OpenCV 模板匹配方案"""
import sys
import random
import time
import ctypes
import cv2
import numpy as np
from pathlib import Path

from window import WindowManager
from actions import Actions

# Windows API 常量
HWND_TOPMOST = -1
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SWP_SHOWWINDOW = 0x0040

# 模板目录：frozen 模式下用 _MEIPASS 定位打包资源
if getattr(sys, 'frozen', False):
    TEMPLATE_DIR = Path(sys._MEIPASS) / "step1" / "templates"
else:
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
        self._scale_cache = None  # 缓存 (scale, gray) 元组
        self.stopped = False  # 外部可设置，中断当前流程

    def _think(self, min_sec: float = None, max_sec: float = None):
        """模拟人类思考时间"""
        if min_sec is None:
            min_sec = self.think_delay[0]
        if max_sec is None:
            max_sec = self.think_delay[1]
        time.sleep(random.uniform(min_sec, max_sec))

    def _set_topmost(self, title: str = None, hwnd: int = None) -> bool:
        """将指定窗口置顶。
        title: 窗口标题（模糊匹配）
        hwnd: 窗口句柄（优先使用）
        返回: 是否成功
        """
        user32 = ctypes.windll.user32
        if not hwnd and title:
            hwnd = user32.FindWindowW(None, title)
        if not hwnd:
            print(f"[置顶] 未找到窗口: {title}")
            return False
        result = user32.SetWindowPos(
            hwnd, HWND_TOPMOST, 0, 0, 0, 0,
            SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
        if result:
            print(f"[置顶] 窗口已置顶: {title or hwnd}")
        return bool(result)

    def _match_at_scale(self, screenshot, template, scale,
                        gray=False):
        """在指定缩放比例下做模板匹配，返回 (score, loc, tw, th)
        gray=True 时转灰度匹配，忽略颜色差异。
        """
        sh, sw = screenshot.shape[:2]
        tpl = cv2.resize(template, None, fx=scale, fy=scale)
        th, tw = tpl.shape[:2]
        if th > sh or tw > sw:
            return 0, None, 0, 0
        if gray:
            s_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            t_gray = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
            result = cv2.matchTemplate(
                s_gray, t_gray, cv2.TM_CCOEFF_NORMED)
        else:
            result = cv2.matchTemplate(
                screenshot, tpl, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)
        return max_val, max_loc, tw, th

    def _find_best_scale(self, screenshot, template, gray=False):
        """两阶段自适应缩放：粗扫定范围 → 细搜精确比例"""
        # 阶段1：粗扫，步长0.5，范围0.5~4.0
        coarse = [s / 10 for s in range(5, 45, 5)]
        best_val, best_s = 0, 1.0
        for s in coarse:
            val, _, _, _ = self._match_at_scale(
                screenshot, template, s, gray)
            if val > best_val:
                best_val, best_s = val, s

        # 阶段2：在最佳粗扫点 ±0.5 范围内细搜，步长0.1
        lo = max(0.3, best_s - 0.5)
        hi = best_s + 0.5
        fine_best_val, fine_best_s = best_val, best_s
        s = lo
        while s <= hi + 0.01:
            val, _, _, _ = self._match_at_scale(
                screenshot, template, s, gray)
            if val > fine_best_val:
                fine_best_val, fine_best_s = val, s
            s += 0.1

        return fine_best_s, fine_best_val

    def _find_all_at_scale(self, screenshot, template,
                           scale, threshold, gray=False):
        """在指定缩放下找出所有超过阈值的匹配点。
        返回 [(score, cx, cy), ...] cx/cy 为图片坐标。
        """
        sh, sw = screenshot.shape[:2]
        tpl = cv2.resize(template, None, fx=scale, fy=scale)
        th, tw = tpl.shape[:2]
        if th > sh or tw > sw:
            return []
        if gray:
            s_g = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
            t_g = cv2.cvtColor(tpl, cv2.COLOR_BGR2GRAY)
            result = cv2.matchTemplate(
                s_g, t_g, cv2.TM_CCOEFF_NORMED)
        else:
            result = cv2.matchTemplate(
                screenshot, tpl, cv2.TM_CCOEFF_NORMED)
        locs = np.where(result >= threshold)
        matches = []
        for py, px in zip(*locs):
            score = float(result[py, px])
            cx = px + tw // 2
            cy = py + th // 2
            # 去重：与已有匹配距离 < 30 像素的跳过
            too_close = False
            for _, mx, my in matches:
                if abs(cx - mx) < 30 and abs(cy - my) < 30:
                    too_close = True
                    break
            if not too_close:
                matches.append((score, cx, cy))
        return matches

    def _find_template_screen(self, template_name: str | list,
                              threshold: float = 0.6,
                              gray: bool = False,
                              color_only: bool = False) -> tuple:
        """在屏幕截图中查找模板，返回屏幕坐标。
        template_name: 单个模板名或模板列表（所有模板一起匹配，取分数最高的）。
        首次：自适应搜索最佳缩放并缓存。
        后续：用缓存比例直接匹配。
        gray=True 时用灰度匹配（忽略选中/未选中颜色差异）。
        color_only=True 时禁用灰度回退（需要靠颜色区分时使用）。
        """
        # 截图只做一次
        image_bytes, img_size, vscreen = (
            self.window.capture_screen(max_width=9999))
        vx, vy, vw, vh = vscreen

        img_arr = np.frombuffer(image_bytes, np.uint8)
        screenshot = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)
        sh, sw = screenshot.shape[:2]

        # 统一转成列表处理
        templates = template_name if isinstance(template_name, list) else [template_name]

        # 对所有模板进行匹配，收集结果
        best_result = None  # (score, sx, sy, tpl_name)
        for tpl_name in templates:
            tpl_path = TEMPLATE_DIR / tpl_name
            if not tpl_path.exists():
                print(f"[模板匹配] 找不到模板文件: {tpl_path}")
                continue
            tpl_bytes = np.fromfile(str(tpl_path), dtype=np.uint8)
            template = cv2.imdecode(tpl_bytes, cv2.IMREAD_COLOR)
            if template is None:
                print(f"[模板匹配] 模板文件损坏: {tpl_path}")
                continue

            # 确定缩放比例（首次锁定）
            if self._scale_cache is None:
                best_s, best_val = self._find_best_scale(
                    screenshot, template, gray)
                if best_val >= threshold:
                    self._scale_cache = best_s
                    mode = "灰度" if gray else "彩色"
                    print(f"[模板匹配] 缩放{best_s:.1f}x 锁定({mode})")

            if self._scale_cache is None:
                # 首个模板没锁定成功，尝试下一个
                continue

            # 用缓存比例匹配
            val, loc, tw, th = self._match_at_scale(
                screenshot, template, self._scale_cache, gray)
            # 彩色失败时自动试灰度（color_only 时跳过）
            if val < threshold and not gray and not color_only:
                val, loc, tw, th = self._match_at_scale(
                    screenshot, template, self._scale_cache, True)

            if val >= threshold:
                cx = loc[0] + tw // 2
                cy = loc[1] + th // 2
                sx = vx + int(cx / sw * vw)
                sy = vy + int(cy / sh * vh)
                if best_result is None or val > best_result[0]:
                    best_result = (val, sx, sy, tpl_name)

        if best_result:
            val, sx, sy, tpl_name = best_result
            print(f"[模板匹配] {tpl_name}: "
                  f"score={val:.3f} screen=({sx},{sy})")
            return sx, sy

        tpl_display = templates[0] if len(templates) == 1 else f"{len(templates)}个模板"
        print(f"[模板匹配] {tpl_display}: 未找到")
        return None

    def _find_topmost_template_screen(self, template_name: str | list,
                                       threshold: float = 0.6,
                                       color_only: bool = False,
                                       debug_save: bool = False):
        """查找所有匹配，返回 Y 最小的（最上面的）。
        template_name: 单个模板名或模板列表（所有模板一起匹配，合并结果）。
        返回 (屏幕坐标, 图片坐标, screenshot) 或 (None, None, None)
        debug_save=True 时保存带标注的截图到 logs/
        """
        # 截图只做一次
        image_bytes, img_size, vscreen = (
            self.window.capture_screen(max_width=9999))
        vx, vy, vw, vh = vscreen

        img_arr = np.frombuffer(image_bytes, np.uint8)
        screenshot = cv2.imdecode(img_arr, cv2.IMREAD_COLOR)
        sh, sw = screenshot.shape[:2]

        # 统一转成列表处理
        templates = template_name if isinstance(template_name, list) else [template_name]

        # 对所有模板进行匹配，合并结果
        all_matches = []
        for tpl_name in templates:
            tpl_path = TEMPLATE_DIR / tpl_name
            if not tpl_path.exists():
                print(f"[模板匹配] 找不到模板: {tpl_path}")
                continue
            tpl_bytes = np.fromfile(str(tpl_path), dtype=np.uint8)
            template = cv2.imdecode(tpl_bytes, cv2.IMREAD_COLOR)
            if template is None:
                continue

            # 确定缩放比例（首次锁定）
            if self._scale_cache is None:
                best_s, _ = self._find_best_scale(
                    screenshot, template, gray=False)
                self._scale_cache = best_s

            # 查找所有匹配
            matches = self._find_all_at_scale(
                screenshot, template, self._scale_cache,
                threshold, gray=False)
            if not matches and not color_only:
                # 彩色失败，尝试灰度
                matches = self._find_all_at_scale(
                    screenshot, template, self._scale_cache,
                    threshold, gray=True)

            # 记录来源模板
            for m in matches:
                all_matches.append((m[0], m[1], m[2], tpl_name))  # (score, cx, cy, tpl_name)

        if not all_matches:
            tpl_display = templates[0] if len(templates) == 1 else f"{len(templates)}个模板"
            print(f"[模板匹配] {tpl_display}: 未找到匹配")
            return None, None, None

        # 选择策略：分数相近（差值<0.1）时选最上面的，否则选分数最高的
        all_matches.sort(key=lambda m: -m[0])  # 先按分数降序
        best_score = all_matches[0][0]
        # 筛选分数相近的匹配（与最高分差值<0.1）
        similar = [m for m in all_matches
                   if best_score - m[0] < 0.1]
        # 在相近分数中选 Y 最小的（最上面的）
        similar.sort(key=lambda m: m[2])  # 按 Y 升序
        score, cx, cy, matched_tpl = similar[0]
        sx = vx + int(cx / sw * vw)
        sy = vy + int(cy / sh * vh)
        print(f"[模板匹配] {matched_tpl}: "
              f"找到{len(all_matches)}个, 选最上方 "
              f"score={score:.3f} screen=({sx},{sy})")

        # 调试：保存带标注的截图
        if debug_save:
            # 转换回原格式 (score, cx, cy)
            debug_matches = [(m[0], m[1], m[2]) for m in all_matches]
            self._save_debug_screenshot(
                screenshot, debug_matches, matched_tpl)

        return (sx, sy), (cx, cy), screenshot

    def _save_debug_screenshot(self, screenshot, matches,
                               template_name):
        """保存带标注的调试截图"""
        import sys
        if getattr(sys, 'frozen', False):
            log_dir = Path(sys.executable).parent / "logs"
        else:
            log_dir = Path(__file__).parent.parent / "logs"
        log_dir.mkdir(exist_ok=True)

        debug_img = screenshot.copy()
        for i, (score, cx, cy) in enumerate(matches):
            color = (0, 255, 0) if i == 0 else (0, 0, 255)
            cv2.rectangle(debug_img,
                          (cx - 40, cy - 15),
                          (cx + 40, cy + 15),
                          color, 2)
            cv2.putText(debug_img, f"{i}:{score:.2f}",
                        (cx - 35, cy - 20),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, color, 1)
            # 标注昵称区域（按钮左边）
            cv2.rectangle(debug_img,
                          (cx - 250, cy - 20),
                          (cx - 50, cy + 20),
                          (255, 0, 0), 1)  # 蓝色虚线区域

        debug_path = log_dir / f"debug_{template_name}"
        cv2.imwrite(str(debug_path), debug_img)
        print(f"[调试] 截图已保存: {debug_path}")

    def _extract_nickname(self, screenshot, img_pos) -> str:
        """从截图中裁剪按钮左边区域，用 Windows OCR 提取昵称。
        img_pos = (cx, cy) 是按钮在图片中的坐标。
        返回昵称字符串。
        """
        cx, cy = img_pos
        h, w = screenshot.shape[:2]

        # 裁剪区域：按钮左边 10~200 像素，上下各 25 像素
        x1 = max(0, cx - 200)
        x2 = max(0, cx - 10)
        y1 = max(0, cy - 25)
        y2 = min(h, cy + 25)

        if x2 <= x1 or y2 <= y1:
            print("[昵称提取] 裁剪区域无效")
            return ''

        crop = screenshot[y1:y2, x1:x2]

        # 调试：保存裁剪图
        import sys
        if getattr(sys, 'frozen', False):
            log_dir = Path(sys.executable).parent / "logs"
        else:
            log_dir = Path(__file__).parent.parent / "logs"
        log_dir.mkdir(exist_ok=True)
        crop_path = log_dir / "nickname_crop.png"
        cv2.imwrite(str(crop_path), crop)
        print(f"[昵称提取] 裁剪图已保存: {crop_path}")

        # Windows OCR（内存中识别，不写磁盘）
        try:
            import winocr
            result = winocr.recognize_cv2_sync(crop, lang='zh-Hans')
            lines = [line['text'] for line in result.get('lines', [])]
            nickname = ' '.join(lines).strip()
            if nickname:
                print(f"[昵称提取] OCR 结果: {nickname}")
            else:
                print("[昵称提取] OCR 未识别到文字")
            return nickname
        except Exception as e:
            print(f"[昵称提取] OCR 失败: {e}")
            return ''

    def _click_template_screen(self, template_name: str, fail_msg: str = None,
                               threshold: float = 0.6,
                               color_only: bool = False,
                               topmost: bool = False) -> bool:
        """模板匹配 -> 点击屏幕坐标
        topmost=True 时匹配多个结果后选最上方的（Y 最小）
        """
        if topmost:
            screen_pos, _, _ = self._find_topmost_template_screen(
                template_name, threshold, color_only=color_only)
            coords = screen_pos
        else:
            coords = self._find_template_screen(
                template_name, threshold, color_only=color_only)
        if not coords:
            if fail_msg:
                print(fail_msg)
            return False
        self.actions.click(*coords)
        return True

    # ========== 业务流程 ==========

    def add_friend(self, phone_or_wechat: str) -> tuple[str, str]:
        """加好友流程，每步前检查 stopped。
        返回: (status, nickname)
        status: 'ok' 成功 / 'already' 已是好友 / 'fail' 失败
        nickname: 从搜索结果提取的微信昵称（可能为空）
        """
        print(f"[加好友] 开始添加: {phone_or_wechat}")

        # 置顶企业微信主窗口，避免被其他窗口遮挡
        self._set_topmost("企业微信")

        self.window.bring_to_front()
        self._think(0.3, 0.5)

        steps = [
            # (模板, 失败提示, 阈值, 最小等待, 最大等待, color_only, topmost)
            (["1_btn_contacts.png", "1_btn_contacts_color.png"],
             "[加好友] 无法识别通讯录按钮", 0.6, 1.0, 2.0, True, False),
            (["2_btn_new_customer.png", "2_btn_new_customer_color.png"],
             "[加好友] 无法识别'新的客户'选项", 0.6, 0.8, 1.5, True, True),
            ("3_btn_add.png", "[加好友] 无法识别添加按钮",
             0.4, 1.5, 2.5, True, False),
        ]

        for tpl, msg, thr, t_min, t_max, c_only, top in steps:
            if self.stopped:
                print("[加好友] 已中断"); return 'fail', ''
            if not self._click_template_screen(tpl, msg,
                                               threshold=thr,
                                               color_only=c_only,
                                               topmost=top):
                return 'fail', ''
            self._think(t_min, t_max)

        # 弹窗已打开，立即置顶
        self._set_topmost("添加客户")

        # 步骤5：输入手机号
        if self.stopped:
            print("[加好友] 已中断"); return 'fail', ''
        self.actions.type_text(phone_or_wechat)
        self._think(0.2, 0.5)
        self.actions.press('enter')
        self._think(1.5, 3.0)

        # 置顶"添加客户"弹窗，避免后续操作导致失焦
        self._set_topmost("添加客户")

        # 步骤5.5：查找所有"添加"按钮，选最上面的（企业微信优先）
        # 搜索结果可能有企微+个微两行，企微在上方
        if self.stopped:
            print("[加好友] 已中断"); return 'fail', ''
        screen_pos, img_pos, screenshot = (
            self._find_topmost_template_screen(
                "4_btn_add_contact.png", threshold=0.4,
                color_only=True, debug_save=False))
        nickname = ''
        if screen_pos:
            # 找到"添加"按钮 → 点击
            self.actions.click(*screen_pos)
            # 提取昵称（Windows OCR，内存中识别）
            if img_pos and screenshot is not None:
                nickname = self._extract_nickname(screenshot, img_pos)
        else:
            # "添加"没找到 → 检测"已添加"
            if self._find_template_screen(
                    "btn_already_friends.png", threshold=0.8,
                    color_only=True):
                print(f"[加好友] {phone_or_wechat} 已是好友，跳过")
                return 'already', ''
            print(f"[加好友] 未找到联系人: {phone_or_wechat}")
            return 'fail', ''
        self._think(0.5, 1.5)

        # 步骤7：点击"发送"
        if self.stopped:
            print("[加好友] 已中断"); return 'fail', nickname
        if not self._click_template_screen(
                "5_btn_send.png", "[加好友] 无法识别发送按钮",
                color_only=True):
            return 'fail', nickname

        print(f"[加好友] 已发送好友申请: {phone_or_wechat}"
              f" 昵称={nickname or '未提取'}")
        return 'ok', nickname
