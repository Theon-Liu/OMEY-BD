"""Step3: 自动拉群 + 发送话术 - 主程序

从 step2/pending_tasks.json 读取新好友，自动建群并发送话术。
话术和附件从飞书多维表格读取。拉群成功后回写飞书"已通过拉群"字段。
"""
import sys
import json
import yaml
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext
from pathlib import Path

_HERE = Path(__file__).parent
if __name__ == '__main__':
    sys.path.insert(0, str(_HERE))
    sys.path.insert(0, str(_HERE.parent))

from flow import GroupFlow
from feishu import fetch_message
from feishu_client import FeishuClient


class GroupBotGUI:
    """Step3 拉群操作面板"""

    def __init__(self, config: dict = None):
        self.config = config or self._load_config()
        self.flow = None
        self.running = False
        self.message_text = ''
        self.flow_send_file = ''
        self.feishu = self._init_feishu()
        self._build_ui()

    @staticmethod
    def _load_config() -> dict:
        root_cfg = _HERE.parent / 'config.yaml'
        if root_cfg.exists():
            with open(root_cfg, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        local_cfg = _HERE / 'config.yaml'
        with open(local_cfg, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def _init_feishu(self) -> FeishuClient | None:
        cfg = self.config.get('feishu', {})
        aid = cfg.get('app_id', '')
        sec = cfg.get('app_secret', '')
        if aid and sec:
            return FeishuClient(aid, sec)
        return None

    def _get_queue_path(self) -> Path:
        data_cfg = self.config.get('data', {})
        rel = data_cfg.get(
            'pending_tasks', 'step2/pending_tasks.json')
        return (_HERE.parent / rel).resolve()

    def _build_ui(self):
        self.root = tk.Tk()
        self.root.title("企业微信自动拉群 - Step3")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        btn_frame = ttk.LabelFrame(
            main_frame, text="操作", padding=10)
        btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(btn_frame, text="查看待处理",
                   command=self._show_pending).pack(
            side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="刷新话术",
                   command=self._refresh_message).pack(
            side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="执行拉群",
                   command=self._run_tasks).pack(
            side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="停止",
                   command=self._stop).pack(
            side=tk.LEFT, padx=5)

        log_frame = ttk.LabelFrame(
            main_frame, text="日志", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.log_text = scrolledtext.ScrolledText(
            log_frame, height=12, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)

        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame,
                  textvariable=self.status_var).pack(
            anchor=tk.W)

    def _log(self, msg: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _load_queue(self) -> list:
        qpath = self._get_queue_path()
        if qpath.exists():
            return json.loads(
                qpath.read_text(encoding='utf-8'))
        return []

    def _save_queue(self, tasks: list):
        qpath = self._get_queue_path()
        qpath.write_text(
            json.dumps(tasks, ensure_ascii=False,
                       indent=2),
            encoding='utf-8')

    def _show_pending(self):
        tasks = self._load_queue()
        pending = [t for t in tasks
                   if t.get('status') in
                   ('pending', 'failed')]
        self._log(f"--- 待处理: {len(pending)} 个 ---")
        if self.message_text:
            self._log(
                f"  话术: {self.message_text[:50]}...")
        else:
            self._log("  话术: 未加载")
        for t in pending:
            name = t['data'].get('name', '未知')
            self._log(f"  {name}")

    def _refresh_message(self):
        self._log("[话术] 正在从飞书读取...")
        def task():
            try:
                text, fpath = fetch_message(
                    self.config,
                    save_dir=_HERE / 'attachments')
                if text:
                    self.message_text = text
                    self.flow_send_file = fpath
                    self._log(
                        f"[话术] {text[:80]}...")
                else:
                    self._log("[话术] 无有效记录")
            except Exception as e:
                self._log(f"[话术] 失败: {e}")
        threading.Thread(
            target=task, daemon=True).start()

    def _stop(self):
        self.running = False
        self.status_var.set("已停止")
        self._log("[停止] 用户手动停止")

    def _find_feishu_record(self, name: str) -> dict | None:
        """根据达人名称在飞书表中查找 record_id"""
        if not self.feishu:
            return None
        sources = self.config.get(
            'add_friend', {}).get('sources', [])
        for src in sources:
            url = (f"{self.feishu.BASE}/bitable/v1/apps/"
                   f"{src['app_token']}/tables/"
                   f"{src['table_id']}/records")
            resp = __import__('requests').get(
                url, headers=self.feishu._headers(),
                params={"page_size": 100,
                        "filter": f'CurrentValue.[达人名称] = "{name}"'},
                timeout=10)
            data = resp.json()
            items = data.get('data', {}).get('items', [])
            if items:
                return {
                    "record_id": items[0]["record_id"],
                    "app_token": src["app_token"],
                    "table_id": src["table_id"],
                }
        return None

    def _run_tasks(self):
        if self.running:
            return
        if not self.flow:
            self.flow = GroupFlow(self.config)
        self.running = True
        self.status_var.set("执行中...")

        def worker():
            tasks = self._load_queue()
            pending = [i for i, t in enumerate(tasks)
                       if t.get('status') in
                       ('pending', 'failed')]
            self._log(
                f"[开始] {len(pending)} 个待处理")

            for idx in pending:
                if not self.running:
                    break
                task = tasks[idx]
                name = task['data'].get('name', '未知')
                self._log(f"[处理] {name}...")
                try:
                    ok = self.flow.create_group(
                        name, self.message_text,
                        self.flow_send_file)
                    tasks[idx]['status'] = (
                        'done' if ok else 'failed')
                    self._log(
                        f"[结果] {name}: "
                        f"{'成功' if ok else '失败'}")
                    # 拉群成功 → 回写飞书
                    if ok and self.feishu:
                        rec = self._find_feishu_record(
                            name)
                        if rec:
                            self.feishu.mark_grouped(
                                rec["app_token"],
                                rec["table_id"],
                                rec["record_id"])
                            self._log(
                                f"  已回写飞书")
                except Exception as e:
                    tasks[idx]['status'] = 'failed'
                    self._log(f"[异常] {name}: {e}")
                self._save_queue(tasks)

            self.running = False
            self.status_var.set("就绪")
            self._log("[完成] 所有任务处理完毕")

        threading.Thread(
            target=worker, daemon=True).start()

    def run(self):
        self.root.mainloop()


def main():
    root_cfg = _HERE.parent / 'config.yaml'
    if not root_cfg.exists():
        print("错误: 找不到 config.yaml")
        sys.exit(1)
    app = GroupBotGUI()
    app.run()


if __name__ == '__main__':
    main()
