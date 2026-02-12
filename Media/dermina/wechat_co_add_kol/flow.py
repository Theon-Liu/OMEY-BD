"""业务流程模块"""
import json
import re
import time
from pathlib import Path

from .window import WindowManager
from .actions import Actions
from .vision import AIManager


class WeComFlow:
    """企业微信业务流程"""

    def __init__(self, config: dict):
        self.config = config
        self.window = WindowManager(config)
        self.actions = Actions(config)
        self.ai = AIManager(config)

    def _capture_wecom(self) -> bytes:
        """截取企业微信窗口"""
        bbox = self.window.get_window_rect()
        if not bbox:
            raise RuntimeError("找不到企业微信窗口，请确保已打开")
        return self.ai.capture_screen(bbox)

    def _ask_vision(self, prompt: str) -> str:
        """截图并询问视觉模型（便宜）"""
        image_bytes = self._capture_wecom()
        return self.ai.analyze_screen(image_bytes, prompt)

    def _ask_chat(self, messages: list) -> str:
        """调用对话模型（高级）"""
        return self.ai.generate_reply(messages)

    def _parse_coordinates(self, response: str) -> tuple:
        """从大模型回复中提取坐标"""
        # 尝试匹配 JSON 格式
        json_match = re.search(r'\{[^}]*"x"\s*:\s*(\d+)[^}]*"y"\s*:\s*(\d+)[^}]*\}', response)
        if json_match:
            return int(json_match.group(1)), int(json_match.group(2))

        # 尝试匹配 (x, y) 格式
        coord_match = re.search(r'\((\d+)\s*,\s*(\d+)\)', response)
        if coord_match:
            return int(coord_match.group(1)), int(coord_match.group(2))

        # 尝试匹配 x=123, y=456 格式
        xy_match = re.search(r'x\s*[=:]\s*(\d+).*y\s*[=:]\s*(\d+)', response, re.IGNORECASE)
        if xy_match:
            return int(xy_match.group(1)), int(xy_match.group(2))

        return None

    def _offset_to_screen(self, x: int, y: int) -> tuple:
        """将窗口内坐标转换为屏幕坐标"""
        bbox = self.window.get_window_rect()
        return bbox[0] + x, bbox[1] + y

    # ========== 业务流程 ==========

    def add_friend(self, phone_or_wechat: str) -> bool:
        """
        加好友流程（步骤 9-15）
        1. 打开通讯录
        2. 点击新客户 -> 添加
        3. 输入手机号/微信号
        4. 点击添加 -> 发送
        """
        print(f"[加好友] 开始添加: {phone_or_wechat}")

        # 确保窗口在前台
        self.window.bring_to_front()
        time.sleep(0.5)

        # 询问大模型：通讯录按钮在哪
        response = self._ask_vision(
            "这是企业微信的截图。请找到左侧导航栏中的'通讯录'按钮，"
            "返回它的中心坐标，格式：{\"x\": 123, \"y\": 456}"
        )
        coords = self._parse_coordinates(response)
        if not coords:
            print(f"[加好友] 无法识别通讯录按钮: {response}")
            return False

        # 点击通讯录
        screen_x, screen_y = self._offset_to_screen(*coords)
        self.actions.click(screen_x, screen_y)
        time.sleep(0.5)

        # 询问大模型：添加按钮在哪
        response = self._ask_vision(
            "这是企业微信通讯录页面的截图。请找到右上角的'添加'或'+新客户'按钮，"
            "返回它的中心坐标，格式：{\"x\": 123, \"y\": 456}"
        )
        coords = self._parse_coordinates(response)
        if not coords:
            print(f"[加好友] 无法识别添加按钮: {response}")
            return False

        screen_x, screen_y = self._offset_to_screen(*coords)
        self.actions.click(screen_x, screen_y)
        time.sleep(0.5)

        # 输入手机号/微信号（脚本操作）
        self.actions.type_text(phone_or_wechat)
        self.actions.press('enter')
        time.sleep(1)

        # 询问大模型：是否找到联系人，添加按钮在哪
        response = self._ask_vision(
            "这是企业微信搜索联系人的结果页面。"
            "如果找到了联系人，请返回'添加'按钮的坐标，格式：{\"x\": 123, \"y\": 456}。"
            "如果没找到联系人或显示'无法找到'，请返回：{\"status\": \"not_found\"}"
        )

        if 'not_found' in response:
            print(f"[加好友] 未找到联系人: {phone_or_wechat}")
            return False

        coords = self._parse_coordinates(response)
        if coords:
            screen_x, screen_y = self._offset_to_screen(*coords)
            self.actions.click(screen_x, screen_y)
            time.sleep(0.5)

            # 点击发送
            response = self._ask_vision(
                "这是添加好友的确认页面。请找到'发送'或'发送申请'按钮，"
                "返回坐标，格式：{\"x\": 123, \"y\": 456}"
            )
            coords = self._parse_coordinates(response)
            if coords:
                screen_x, screen_y = self._offset_to_screen(*coords)
                self.actions.click(screen_x, screen_y)
                print(f"[加好友] 已发送好友申请: {phone_or_wechat}")
                return True

        return False

    def create_group(self, friend_name: str, group_members: list) -> bool:
        """
        建群流程（步骤 16-19）
        1. 选中已通过的好友
        2. 点击右上角 +
        3. 选择群成员
        4. 创建群聊
        """
        print(f"[建群] 开始为 {friend_name} 建群，成员: {group_members}")

        self.window.bring_to_front()
        time.sleep(0.5)

        # 询问大模型：找到指定好友
        response = self._ask_vision(
            f"这是企业微信的截图。请在聊天列表或通讯录中找到名为'{friend_name}'的联系人，"
            f"返回他的坐标，格式：{{\"x\": 123, \"y\": 456}}。"
            f"如果找不到，返回：{{\"status\": \"not_found\"}}"
        )

        if 'not_found' in response:
            print(f"[建群] 找不到联系人: {friend_name}")
            return False

        coords = self._parse_coordinates(response)
        if not coords:
            return False

        screen_x, screen_y = self._offset_to_screen(*coords)
        self.actions.click(screen_x, screen_y)
        time.sleep(0.5)

        # 点击右上角 + 发起群聊
        response = self._ask_vision(
            "这是企业微信聊天窗口。请找到右上角用于发起群聊的'+'按钮，"
            "返回坐标，格式：{\"x\": 123, \"y\": 456}"
        )
        coords = self._parse_coordinates(response)
        if coords:
            screen_x, screen_y = self._offset_to_screen(*coords)
            self.actions.click(screen_x, screen_y)
            time.sleep(0.5)

        # 选择群成员（需要多次调用大模型找人）
        for member in group_members:
            response = self._ask_vision(
                f"这是选择群成员的页面。请找到名为'{member}'的联系人并返回坐标，"
                f"格式：{{\"x\": 123, \"y\": 456}}。找不到返回：{{\"status\": \"not_found\"}}"
            )
            coords = self._parse_coordinates(response)
            if coords:
                screen_x, screen_y = self._offset_to_screen(*coords)
                self.actions.click(screen_x, screen_y)
                time.sleep(0.3)

        # 确认创建群聊
        response = self._ask_vision(
            "请找到'完成'或'确定'按钮来创建群聊，返回坐标"
        )
        coords = self._parse_coordinates(response)
        if coords:
            screen_x, screen_y = self._offset_to_screen(*coords)
            self.actions.click(screen_x, screen_y)
            print(f"[建群] 群聊创建成功")
            return True

        return False

    def send_materials(self, text_file: str = None, attachment: str = None) -> bool:
        """
        发送资料流程（步骤 20-23）
        1. 发送文字模板
        2. 发送附件文件
        """
        print("[发资料] 开始发送资料")

        files_cfg = self.config.get('files', {})
        text_file = text_file or files_cfg.get('text_template')
        attachment = attachment or files_cfg.get('mechanism_file')

        # 发送文字
        if text_file and Path(text_file).exists():
            content = Path(text_file).read_text(encoding='utf-8')
            self.actions.type_chinese(content)
            self.actions.press('enter')
            print(f"[发资料] 已发送文字模板")
            time.sleep(0.5)

        # 发送文件（通过拖拽或剪贴板）
        if attachment and Path(attachment).exists():
            # 这里简化处理：让用户手动拖拽，或用大模型辅助
            print(f"[发资料] 请手动发送文件: {attachment}")
            # TODO: 实现文件发送自动化

        return True

    def check_friend_accepted(self, friend_name: str) -> bool:
        """检查好友是否已通过申请"""
        response = self._ask_vision(
            f"这是企业微信的截图。请检查是否有来自'{friend_name}'的新消息或好友通过通知。"
            f"如果已通过，返回：{{\"status\": \"accepted\"}}。"
            f"如果还在等待，返回：{{\"status\": \"pending\"}}"
        )
        return 'accepted' in response
