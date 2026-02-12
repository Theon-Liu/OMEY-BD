"""个人微信 BD 自动化 — 主入口"""
import argparse
import sys
import os

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(__file__))

from core.feishu_client import load_config


def cmd_pull(args, config):
    """从飞书拉取待添加达人列表"""
    from core.feishu_client import read_talents
    from p1_add_friend.scheduler import generate_queue

    source = config.get("source", "both")
    talents = read_talents(source)
    if not talents:
        print("没有待添加的达人")
        return
    generate_queue(talents, config)


def cmd_check(args, config):
    """检查微信连接状态"""
    from core import wechat_core
    if wechat_core.check_connection():
        info = wechat_core.get_self_info()
        print(f"微信已连接: {info['wxid']}")
    else:
        print("微信未连接，请确保微信已登录且 WCF 版本兼容")


def cmd_run(args, config):
    """执行添加好友任务"""
    from core import wechat_core
    from p1_add_friend.scheduler import execute_queue

    if not wechat_core.check_connection():
        print("微信未连接，无法执行")
        sys.exit(1)

    require_review = config.get("add_friend", {}).get("require_review", True)
    if require_review and not args.confirmed:
        print("请先检查 data/add_queue.json，确认后加 --confirmed 参数运行")
        print("  python main.py run --confirmed")
        return

    try:
        stats = execute_queue(config)
        print(f"\n执行结果: {stats}")
    finally:
        wechat_core.cleanup()


def cmd_status(args, config):
    """查看队列状态"""
    from p1_add_friend.scheduler import load_queue
    queue = load_queue()
    if not queue:
        print("队列为空")
        return

    items = queue.get("items", [])
    status_count = {}
    for item in items:
        s = item.get("status", "unknown")
        status_count[s] = status_count.get(s, 0) + 1

    print(f"队列生成时间: {queue.get('generated_at')}")
    print(f"总数: {len(items)}")
    for s, c in status_count.items():
        print(f"  {s}: {c}")


def cmd_listen(args, config):
    """启动消息监听（P2-P5 的基础，后续阶段使用）"""
    from core import wechat_core

    if not wechat_core.check_connection():
        print("微信未连接，无法启动监听")
        sys.exit(1)

    print("消息监听启动（Ctrl+C 停止）")
    print("当前仅打印消息，P4 AI 对话功能待实现")

    def print_msg(msg):
        print(f"[msg] {msg}")

    wechat_core.on_message(print_msg)
    try:
        wechat_core.start_listening()
    finally:
        wechat_core.cleanup()


def main():
    parser = argparse.ArgumentParser(description="个人微信 BD 自动化工具")
    sub = parser.add_subparsers(dest="command", help="可用命令")

    sub.add_parser("pull", help="从飞书拉取待添加达人")
    sub.add_parser("check", help="检查微信连接状态")

    run_p = sub.add_parser("run", help="执行添加好友任务")
    run_p.add_argument("--confirmed", action="store_true", help="确认已审核队列")

    sub.add_parser("status", help="查看队列状态")
    sub.add_parser("listen", help="启动消息监听（P2-P5）")

    args = parser.parse_args()
    config = load_config()

    commands = {
        "pull": cmd_pull,
        "check": cmd_check,
        "run": cmd_run,
        "status": cmd_status,
        "listen": cmd_listen,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args, config)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
