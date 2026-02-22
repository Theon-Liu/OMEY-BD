"""视觉方案的流程辅助方法（从原 flow.py 提取）

这些方法用于 AI 视觉模型方案，通过截图 -> 大模型识别 -> 解析坐标 -> 点击。
Step2 可以将这些方法集成到新的 flow 类中。

使用方式：
    from vision import AIManager
    self.ai = AIManager(config)
    # 然后调用下面的方法
"""
import re


def parse_coordinates(response: str) -> tuple:
    """从大模型回复中提取坐标"""
    # JSON 格式: {"x": 123, "y": 456}
    json_match = re.search(
        r'\{[^}]*"x"\s*:\s*(\d+)[^}]*"y"\s*:\s*(\d+)[^}]*\}', response)
    if json_match:
        return int(json_match.group(1)), int(json_match.group(2))

    # (x, y) 格式
    coord_match = re.search(r'\((\d+)\s*,\s*(\d+)\)', response)
    if coord_match:
        return int(coord_match.group(1)), int(coord_match.group(2))

    # x=123, y=456 格式
    xy_match = re.search(
        r'x\s*[=:]\s*(\d+).*y\s*[=:]\s*(\d+)', response, re.IGNORECASE)
    if xy_match:
        return int(xy_match.group(1)), int(xy_match.group(2))

    return None


# ========== 以下是原 flow.py 中 AI 视觉相关的方法签名和逻辑 ==========
#
# def _ask_and_click(self, prompt, fail_msg=None, debug_name=None):
#     """窗口截图(PrintWindow) -> AI识别 -> 解析坐标 -> 点击"""
#     image_bytes, scale_ratio = self.window.capture(max_width=800, force=True)
#     response = self.ai.analyze_screen(image_bytes, prompt)
#     if 'not_found' in response.lower():
#         return False
#     coords = parse_coordinates(response)
#     if not coords:
#         return False
#     # 图片坐标 / scale_ratio = 窗口坐标
#     window_x = int(coords[0] / scale_ratio)
#     window_y = int(coords[1] / scale_ratio)
#     # 窗口坐标 + 窗口左上角 = 屏幕坐标
#     rect = self.window.get_window_rect()
#     self.actions.click(rect[0] + window_x, rect[1] + window_y)
#     return True
#
# def _ask_and_click_screen(self, prompt, fail_msg=None, debug_name=None):
#     """全屏截图(mss) -> AI识别 -> 解析坐标 -> 点击"""
#     image_bytes, img_size, vscreen = self.window.capture_screen(max_width=1200)
#     img_w, img_h = img_size
#     vx, vy, vw, vh = vscreen
#     response = self.ai.analyze_screen(image_bytes, prompt)
#     if 'not_found' in response.lower():
#         return False
#     coords = parse_coordinates(response)
#     if not coords:
#         return False
#     # 图片坐标占比 * 显示器尺寸 + 显示器原点 = 屏幕坐标
#     screen_x = vx + int(coords[0] / img_w * vw)
#     screen_y = vy + int(coords[1] / img_h * vh)
#     self.actions.click(screen_x, screen_y)
#     return True
