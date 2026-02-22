"""企业微信自动加好友 - 主程序

支持两种模式：
1. 手动输入手机号添加
2. 从飞书多维表格批量读取（手机号非空 & 已申请为空），添加后回写时间
"""
import sys
import yaml
import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from pathlib import Path

# 添加当前目录和父目录到 sys.path
_HERE = Path(__file__).parent
if __name__ == '__main__':
    sys.path.insert(0, str(_HERE))
    sys.path.insert(0, str(_HERE.parent))

from flow import WeComFlow
from feishu_client import FeishuClient


class WeComBotGUI:
    """加好友操作面板"""

    def __init__(self, config: dict = None):
        self.config = config or self._load_config()
        self.flow = None
        self.running = False
        self.added_today = 0
        self.feishu = self._init_feishu()
        self._build_ui()

    @staticmethod
    def _load_config() -> dict:
        # 优先读根目录 config.yaml
        root_cfg = _HERE.parent / 'config.yaml'
        if root_cfg.exists():
            with open(root_cfg, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        local_cfg = _HERE / 'config.yaml'
        with open(local_cfg, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def _init_feishu(self) -> FeishuClient | None:
        cfg = self.config.get('feishu', {})
        app_id = cfg.get('app_id', '')
        app_secret = cfg.get('app_secret', '')
        if app_id and app_secret:
            return FeishuClient(app_id, app_secret)
        return None

    @property
    def daily_limit(self) -> int:
        return self.config.get('add_friend', {}).get(
            'daily_limit', 20)

    def _build_ui(self):
        self.root = tk.Tk()
        self.root.title("企业微信自动加好友 - Step1")
        self.root.geometry("520x380")
        self.root.resizable(False, False)

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 手动输入区
        input_frame = ttk.LabelFrame(
            main_frame, text="手动加好友", padding=10)
        input_frame.pack(fill=tk.X, pady=5)

        ttk.Label(input_frame, text="手机号:").grid(
            row=0, column=0, sticky=tk.W)
        self.phone_entry = ttk.Entry(input_frame, width=25)
        self.phone_entry.grid(row=0, column=1, padx=5)
        ttk.Button(input_frame, text="添加",
                   command=self._add_friend).grid(
            row=0, column=2)

        # 飞书批量区
        batch_frame = ttk.LabelFrame(
            main_frame, text="飞书批量加好友", padding=10)
        batch_frame.pack(fill=tk.X, pady=5)

        ttk.Button(batch_frame, text="读取待申请",
                   command=self._fetch_phones).pack(
            side=tk.LEFT, padx=5)
        ttk.Button(batch_frame, text="开始批量添加",
                   command=self._batch_add).pack(
            side=tk.LEFT, padx=5)
        ttk.Button(batch_frame, text="停止",
                   command=self._stop).pack(
            side=tk.LEFT, padx=5)
        self.count_var = tk.StringVar(
            value=f"今日: 0/{self.daily_limit}")
        ttk.Label(batch_frame,
                  textvariable=self.count_var).pack(
            side=tk.RIGHT, padx=5)

        # 日志区
        log_frame = ttk.LabelFrame(
            main_frame, text="日志", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.log_text = scrolledtext.ScrolledText(
            log_frame, height=8, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame,
                  textvariable=self.status_var).pack(
            anchor=tk.W)

        # 待处理队列
        self.pending_records = []

    def _log(self, message: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _update_count(self):
        self.count_var.set(
            f"今日: {self.added_today}/{self.daily_limit}")

    def _init_flow(self):
        if not self.flow:
            self.flow = WeComFlow(self.config)

    def _stop(self):
        self.running = False
        self.status_var.set("已停止")
        self._log("[停止] 用户手动停止")

    def _add_friend(self):
        """手动添加单个好友"""
        phone = self.phone_entry.get().strip()
        if not phone:
            messagebox.showwarning("提示", "请输入手机号")
            return
        if self.added_today >= self.daily_limit:
            self._log(f"[限制] 今日已达上限 "
                      f"{self.daily_limit}")
            return

        self._init_flow()
        self.status_var.set("正在添加好友...")
        self._log(f"开始添加好友: {phone}")

        def task():
            try:
                ok = self.flow.add_friend(phone)
                if ok:
                    self.added_today += 1
                    self._update_count()
                    self._log(f"已发送好友申请: {phone}")
                else:
                    self._log(f"添加失败: {phone}")
            except Exception as e:
                self._log(f"错误: {e}")
            finally:
                self.status_var.set("就绪")

        threading.Thread(target=task, daemon=True).start()

    def _fetch_phones(self):
        """从飞书读取待申请手机号"""
        if not self.feishu:
            self._log("[飞书] 未配置飞书凭证")
            return
        sources = self.config.get(
            'add_friend', {}).get('sources', [])
        if not sources:
            self._log("[飞书] 未配置 add_friend.sources")
            return

        self._log("[飞书] 正在读取待申请手机号...")
        self.pending_records = []

        def task():
            remaining = self.daily_limit - self.added_today
            for src in sources:
                if remaining <= 0:
                    break
                records = self.feishu.get_pending_phones(
                    src['app_token'], src['table_id'],
                    limit=remaining)
                self._log(
                    f"  {src.get('name', src['app_token'])}"
                    f": {len(records)} 条待申请")
                self.pending_records.extend(records)
                remaining -= len(records)
            total = len(self.pending_records)
            self._log(f"[飞书] 共 {total} 条待申请"
                      f"（上限 {self.daily_limit}，"
                      f"今日已加 {self.added_today}）")

        threading.Thread(target=task, daemon=True).start()

    def _batch_add(self):
        """批量添加飞书中的待申请手机号"""
        if not self.pending_records:
            self._log("[批量] 无待申请记录，请先点击读取")
            return
        if self.running:
            return

        self._init_flow()
        self.running = True
        self.status_var.set("批量添加中...")

        def worker():
            while (self.pending_records and self.running
                   and self.added_today < self.daily_limit):
                rec = self.pending_records.pop(0)
                phone = rec['phone']
                name = rec.get('name', phone)
                self._log(f"[批量] 添加: {name} ({phone})")

                try:
                    ok = self.flow.add_friend(phone)
                    if ok:
                        self.added_today += 1
                        self._update_count()
                        self._log(f"  成功，回写飞书...")
                        self.feishu.mark_applied(rec)
                    else:
                        self._log(f"  添加失败: {name}")
                except Exception as e:
                    self._log(f"  异常: {e}")

            if self.added_today >= self.daily_limit:
                self._log(f"[批量] 达到每日上限 "
                          f"{self.daily_limit}")
            self.running = False
            self.status_var.set("就绪")
            self._log("[批量] 完成")

        threading.Thread(
            target=worker, daemon=True).start()

    def run(self):
        self.root.mainloop()


def main():
    root_cfg = _HERE.parent / 'config.yaml'
    if not root_cfg.exists():
        messagebox.showwarning(
            "配置缺失", "找不到 config.yaml")
        sys.exit(1)
    app = WeComBotGUI()
    app.run()


if __name__ == '__main__':
    main()
