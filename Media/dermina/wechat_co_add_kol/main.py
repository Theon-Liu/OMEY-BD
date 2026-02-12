"""企业微信自动化机器人 - 主程序"""
import sys
import yaml
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path

from flow import WeComFlow


class WeComBotGUI:
    """简单的操作面板"""

    def __init__(self):
        self.config = self._load_config()
        self.flow = None
        self.running = False

        self._build_ui()

    def _load_config(self) -> dict:
        """加载配置文件"""
        config_path = Path(__file__).parent / 'config.yaml'
        if not config_path.exists():
            config_path = Path(__file__).parent / 'config.example.yaml'
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def _build_ui(self):
        """构建界面"""
        self.root = tk.Tk()
        self.root.title("企业微信自动化机器人")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        # 主框架
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 输入区
        input_frame = ttk.LabelFrame(main_frame, text="加好友", padding=10)
        input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(input_frame, text="手机号/微信号:").grid(row=0, column=0, sticky=tk.W)
        self.phone_entry = ttk.Entry(input_frame, width=30)
        self.phone_entry.grid(row=0, column=1, padx=5)
        ttk.Button(input_frame, text="添加", command=self._add_friend).grid(row=0, column=2)

        # 建群区
        group_frame = ttk.LabelFrame(main_frame, text="建群", padding=10)
        group_frame.pack(fill=tk.X, pady=5)

        ttk.Label(group_frame, text="客户名称:").grid(row=0, column=0, sticky=tk.W)
        self.friend_entry = ttk.Entry(group_frame, width=20)
        self.friend_entry.grid(row=0, column=1, padx=5)

        ttk.Label(group_frame, text="内部成员:").grid(row=1, column=0, sticky=tk.W)
        self.members_entry = ttk.Entry(group_frame, width=30)
        self.members_entry.grid(row=1, column=1, padx=5)
        self.members_entry.insert(0, "胡晓笑")  # 默认成员

        ttk.Button(group_frame, text="建群", command=self._create_group).grid(row=0, column=2, rowspan=2)

        # 日志区
        log_frame = ttk.LabelFrame(main_frame, text="日志", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame, textvariable=self.status_var).pack(anchor=tk.W)

    def _log(self, message: str):
        """输出日志"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _init_flow(self):
        """初始化流程控制器"""
        if not self.flow:
            self.flow = WeComFlow(self.config)

    def _add_friend(self):
        """加好友按钮事件"""
        phone = self.phone_entry.get().strip()
        if not phone:
            messagebox.showwarning("提示", "请输入手机号或微信号")
            return

        self._init_flow()
        self.status_var.set("正在添加好友...")
        self._log(f"开始添加好友: {phone}")

        def task():
            try:
                result = self.flow.add_friend(phone)
                if result:
                    self._log(f"✓ 已发送好友申请: {phone}")
                else:
                    self._log(f"✗ 添加失败: {phone}")
            except Exception as e:
                self._log(f"✗ 错误: {e}")
            finally:
                self.status_var.set("就绪")

        threading.Thread(target=task, daemon=True).start()

    def _create_group(self):
        """建群按钮事件"""
        friend = self.friend_entry.get().strip()
        members = [m.strip() for m in self.members_entry.get().split(',') if m.strip()]

        if not friend:
            messagebox.showwarning("提示", "请输入客户名称")
            return

        self._init_flow()
        self.status_var.set("正在建群...")
        self._log(f"开始为 {friend} 建群，成员: {members}")

        def task():
            try:
                result = self.flow.create_group(friend, members)
                if result:
                    self._log(f"✓ 群聊创建成功")
                else:
                    self._log(f"✗ 建群失败")
            except Exception as e:
                self._log(f"✗ 错误: {e}")
            finally:
                self.status_var.set("就绪")

        threading.Thread(target=task, daemon=True).start()

    def run(self):
        """启动GUI"""
        self.root.mainloop()


def main():
    # 检查配置文件
    config_path = Path(__file__).parent / 'config.yaml'
    if not config_path.exists():
        example_path = Path(__file__).parent / 'config.example.yaml'
        if example_path.exists():
            messagebox.showwarning(
                "配置文件缺失",
                f"请复制 config.example.yaml 为 config.yaml 并填入你的 API Key"
            )
        sys.exit(1)

    app = WeComBotGUI()
    app.run()


if __name__ == '__main__':
    main()
