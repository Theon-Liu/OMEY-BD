"""WeChatFerry 微信客户端统一封装

所有阶段（P1-P5）通过此模块操作微信，不直接调用 wcferry。
后续 WCF 版本升级只改此文件，不影响业务层。
"""
import time
from typing import Optional, Callable

_wcf = None
_msg_callbacks: list[Callable] = []


def _get_wcf():
    """获取 WCF 单例"""
    global _wcf
    if _wcf is None:
        try:
            from wcferry import Wcf
            _wcf = Wcf()
            print(f"[wcf] 连接成功，当前账号: {_wcf.get_self_wxid()}")
        except ImportError:
            raise RuntimeError(
                "wcferry 未安装，请运行: pip install wcferry\n"
                "并确保微信版本兼容，参考: https://github.com/lich0821/WeChatFerry"
            )
        except Exception as e:
            raise RuntimeError(f"WCF 连接失败: {e}\n请确保微信已登录且版本兼容")
    return _wcf


def check_connection() -> bool:
    """检查 WCF 是否可用"""
    try:
        wcf = _get_wcf()
        return bool(wcf.get_self_wxid())
    except Exception as e:
        print(f"[wcf] 连接检查失败: {e}")
        return False


def get_self_info() -> dict:
    """获取当前登录账号信息"""
    wcf = _get_wcf()
    return {"wxid": wcf.get_self_wxid()}


# ── P1: 添加好友 ──

def add_friend(wxid_or_phone: str, greeting: str = "") -> dict:
    """搜索并添加好友

    Returns:
        {"success": bool, "msg": str}
    """
    wcf = _get_wcf()
    try:
        # TODO: 安装 wcferry 后确认实际 API
        # 可能的流程：wcf.search_contact() → wcf.add_friend()
        print(f"[wcf] 添加好友: {wxid_or_phone}")
        return {"success": False, "msg": "TODO: 需安装 wcferry 后确认 API"}
    except Exception as e:
        return {"success": False, "msg": str(e)}


# ── P2: 群管理 ──

def create_group(wxids: list[str]) -> Optional[str]:
    """创建群聊，返回群 ID"""
    wcf = _get_wcf()
    try:
        # TODO: wcf.create_chatroom(wxids)
        print(f"[wcf] 创建群聊: {len(wxids)} 人")
        return None
    except Exception as e:
        print(f"[wcf] 创建群失败: {e}")
        return None


def invite_to_group(group_id: str, wxids: list[str]) -> bool:
    """邀请成员入群"""
    wcf = _get_wcf()
    try:
        # TODO: wcf.add_chatroom_members(group_id, wxids)
        return False
    except Exception as e:
        print(f"[wcf] 邀请入群失败: {e}")
        return False


# ── P3: 发送消息/文件 ──

def send_text(receiver: str, text: str) -> bool:
    """发送文本消息（私聊或群聊）"""
    wcf = _get_wcf()
    try:
        wcf.send_text(text, receiver)
        return True
    except Exception as e:
        print(f"[wcf] 发送文本失败: {e}")
        return False


def send_file(receiver: str, file_path: str) -> bool:
    """发送文件"""
    wcf = _get_wcf()
    try:
        wcf.send_file(file_path, receiver)
        return True
    except Exception as e:
        print(f"[wcf] 发送文件失败: {e}")
        return False


# ── P4: 消息监听 ──

def on_message(callback: Callable):
    """注册消息回调"""
    _msg_callbacks.append(callback)


def start_listening():
    """启动消息监听循环"""
    wcf = _get_wcf()
    wcf.enable_receiving_msg()
    print("[wcf] 消息监听已启动")
    try:
        while True:
            msg = wcf.get_msg()
            if msg:
                for cb in _msg_callbacks:
                    try:
                        cb(msg)
                    except Exception as e:
                        print(f"[wcf] 回调异常: {e}")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("[wcf] 监听已停止")
    finally:
        wcf.disable_recv_msg()


# ── 清理 ──

def cleanup():
    """清理 WCF 连接"""
    global _wcf
    if _wcf:
        try:
            _wcf.cleanup()
        except Exception:
            pass
        _wcf = None
        print("[wcf] 已断开连接")
