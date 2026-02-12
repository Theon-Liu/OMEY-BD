"""企业微信自动加好友 - 主程序"""
import sys
import yaml
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path

# 添加当前目录到 sys.path
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).parent))

from flow import WeComFlow


class WeComBotGUI:
    """简单的操作面板"""

    def __init__(self):
        self.config = self._load_config()
        self.flow = None
        self.running = False
        self._build_ui()

    def _load_config(self) -> dict:
        config_path = Path(__file__).parent / 'config.yaml'
        if not config_path.exists():
            config_path = Path(__file__).parent / 'config.example.yaml'
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def _build_ui(self):
        self.root = tk.Tk()
        self.root.title("企业微信自动加好友 - Step1")
        self.root.geometry("500x300")
        self.root.resizable(False, False)

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 输入区
        input_frame = ttk.LabelFrame(main_frame, text="加好友", padding=10)
        input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(input_frame, text="手机号/微信号:").grid(row=0, column=0, sticky=tk.W)
        self.phone_entry = ttk.Entry(input_frame, width=30)
        self.phone_entry.grid(row=0, column=1, padx=5)
        ttk.Button(input_frame, text="添加", command=self._add_friend).grid(row=0, column=2)

        # 日志区
        log_frame = ttk.LabelFrame(main_frame, text="日志", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame, textvariable=self.status_var).pack(anchor=tk.W)

    def _log(self, message: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _init_flow(self):
        if not self.flow:
            self.flow = WeComFlow(self.config)

    def _add_friend(self):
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
                    self._log(f"已发送好友申请: {phone}")
                else:
                    self._log(f"添加失败: {phone}")
            except Exception as e:
                self._log(f"错误: {e}")
            finally:
                self.status_var.set("就绪")

        threading.Thread(target=task, daemon=True).start()

    def run(self):
        self.root.mainloop()


def main():
    config_path = Path(__file__).parent / 'config.yaml'
    if not config_path.exists():
        messagebox.showwarning("配置文件缺失",
                               "请复制 config.example.yaml 为 config.yaml")
        sys.exit(1)
    app = WeComBotGUI()
    app.run()


if __name__ == '__main__':
    main()
