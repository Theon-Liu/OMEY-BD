"""企业微信 BD 自动化工具 - 统一入口

支持：单独执行每个 Step / 一键执行（Step1+Step2并行）/ 随时终止。
"""
import sys
import io
import yaml
import ctypes
import logging
import traceback
import threading
import time
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from pathlib import Path

# Windows DPI 感知 — 必须与 step1/window.py 一致 (Per-Monitor)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()

# frozen (PyInstaller) 兼容
if getattr(sys, 'frozen', False):
    ROOT = Path(sys.executable).parent
else:
    ROOT = Path(__file__).parent

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "step1"))

if getattr(sys, 'frozen', False):
    # PyInstaller frozen 模式：模块已打包，直接 import
    from flow import WeComFlow
else:
    # 源码模式：用文件路径加载避免 step1/flow 和 step3/flow 冲突
    import importlib.util

    def _import_from(name, path):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    _step1_flow = _import_from(
        "step1_flow", ROOT / "step1" / "flow.py")
    WeComFlow = _step1_flow.WeComFlow

from feishu_client import FeishuClient
from step2.poll_contacts import PollService
from step3.flow import GroupFlow
from step3.feishu import fetch_message


def load_config() -> dict:
    cfg_path = ROOT / 'config.yaml'
    with open(cfg_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


# ========== 日志系统 ==========

LOG_DIR = ROOT / 'logs'
LOG_DIR.mkdir(exist_ok=True)

# 单日志文件，客户只需发送这一个文件即可排查问题
_log_file = LOG_DIR / "wecom_bot.log"

logger = logging.getLogger("wecom_bot")
logger.setLevel(logging.DEBUG)

# 文件 handler — 详细格式，含时间戳+线程+级别
_fh = logging.FileHandler(_log_file, encoding='utf-8')
_fh.setLevel(logging.DEBUG)
_fh.setFormatter(logging.Formatter(
    "%(asctime)s [%(levelname)s] %(threadName)s | %(message)s",
    datefmt="%H:%M:%S"))
logger.addHandler(_fh)

# 启动时记录环境信息
logger.info("=" * 60)
logger.info("程序启动")
logger.info(f"Python {sys.version}")
logger.info(f"ROOT: {ROOT}")
logger.info(f"frozen: {getattr(sys, 'frozen', False)}")
logger.info(f"日志文件: {_log_file}")


class StdoutRedirector(io.TextIOBase):
    """将 print 输出重定向到文件日志（不显示在 GUI）"""
    def __init__(self, gui_log_func, original):
        self._gui_log = gui_log_func
        self._original = original

    def write(self, text):
        if text and text.strip():
            msg = text.rstrip()
            # flow/poll 的 print 只写文件日志，不刷 GUI
            logger.debug(msg)
        if self._original:
            self._original.write(text)
        return len(text) if text else 0

    def flush(self):
        if self._original:
            self._original.flush()


class MainApp:
    """统一 GUI 入口"""

    def __init__(self):
        self.config = load_config()
        self.feishu = self._init_feishu()
        self.wecom_flow = None
        self.group_flow = None
        self.poll_svc = None
        self.running_poll = False
        self.running_group = False
        self.running_batch = False
        self.stop_all_flag = False
        self.added_today = {}  # {userid: count} 每个操作微信独立计数
        self.new_friends_count = 0
        self.grouped_count = 0
        self.message_text = ''
        self.send_file = ''
        self.pending_records = []
        self._build_ui()

    def _init_feishu(self):
        cfg = self.config.get('feishu', {})
        aid, sec = cfg.get('app_id', ''), cfg.get('app_secret', '')
        return FeishuClient(aid, sec) if aid and sec else None

    # placeholder: _build_ui, _log, etc.
    def _build_ui(self):
        self.root = tk.Tk()
        self.root.title("企业微信 BD 自动化工具")
        self.root.geometry("800x650")
        self.root.minsize(700, 550)

        main = ttk.Frame(self.root, padding=12)
        main.pack(fill=tk.BOTH, expand=True)

        # === 全局控制 ===
        ctrl = ttk.LabelFrame(main, text="全局控制", padding=10)
        ctrl.pack(fill=tk.X, pady=4)
        ttk.Button(ctrl, text="一键执行全部",
                   command=self._run_all).pack(side=tk.LEFT, padx=6)
        ttk.Button(ctrl, text="全部终止",
                   command=self._stop_all).pack(side=tk.LEFT, padx=6)

        # 操作微信选择器
        ttk.Label(ctrl, text="操作微信:").pack(side=tk.LEFT, padx=(12, 2))
        userids = self.config.get('poll', {}).get(
            'watch_userids', [])
        self.current_userid = tk.StringVar(value="")
        cb = ttk.Combobox(
            ctrl, textvariable=self.current_userid,
            values=userids, state="readonly", width=14)
        cb.pack(side=tk.LEFT, padx=2)
        if not userids:
            cb.set("无可用账号")

        self.global_status = tk.StringVar(value="")
        ttk.Label(ctrl, textvariable=self.global_status,
                  font=("", 10)).pack(side=tk.RIGHT, padx=6)

        # === Step1 加好友（从飞书读取） ===
        f1 = ttk.LabelFrame(main, text="Step1 加好友（飞书）", padding=10)
        f1.pack(fill=tk.X, pady=4)
        ttk.Button(f1, text="一键执行",
                   command=self._run_step1).pack(side=tk.LEFT, padx=6)
        ttk.Button(f1, text="读取飞书",
                   command=self._fetch_phones).pack(side=tk.LEFT, padx=6)
        ttk.Button(f1, text="批量添加",
                   command=self._batch_add).pack(side=tk.LEFT, padx=6)
        ttk.Button(f1, text="停止",
                   command=self._stop_batch).pack(side=tk.LEFT, padx=6)

        self.count_var = tk.StringVar(value="已加 0/20")
        ttk.Label(f1, textvariable=self.count_var,
                  font=("", 10)).pack(side=tk.RIGHT, padx=6)

        # 每日上限选择器（右侧）
        self.daily_limit_var = tk.IntVar(value=20)
        ttk.Spinbox(
            f1, textvariable=self.daily_limit_var,
            from_=1, to=100, width=4,
        ).pack(side=tk.RIGHT, padx=2)
        ttk.Label(f1, text="上限:").pack(side=tk.RIGHT, padx=(6, 2))

        self.pending_var = tk.StringVar(value="待申请: 0")
        ttk.Label(f1, textvariable=self.pending_var,
                  font=("", 10)).pack(side=tk.RIGHT, padx=6)

        # === Step2 检测好友通过 ===
        f2 = ttk.LabelFrame(main, text="Step2 检测好友通过", padding=10)
        f2.pack(fill=tk.X, pady=4)
        ttk.Button(f2, text="开始轮询",
                   command=self._start_poll).pack(side=tk.LEFT, padx=6)
        ttk.Button(f2, text="停止轮询",
                   command=self._stop_poll).pack(side=tk.LEFT, padx=6)
        self.poll_status = tk.StringVar(value="未启动")
        ttk.Label(f2, textvariable=self.poll_status,
                  font=("", 10)).pack(side=tk.RIGHT, padx=6)
        self.new_friends_var = tk.StringVar(value="已通过: 0")
        ttk.Label(f2, textvariable=self.new_friends_var,
                  font=("", 10)).pack(side=tk.RIGHT, padx=6)

        # === Step3 拉群+话术 ===
        f3 = ttk.LabelFrame(main, text="Step3 拉群+话术", padding=10)
        f3.pack(fill=tk.X, pady=4)
        ttk.Button(f3, text="一键执行",
                   command=self._run_step3).pack(side=tk.LEFT, padx=6)
        ttk.Button(f3, text="刷新话术",
                   command=self._refresh_msg).pack(side=tk.LEFT, padx=6)
        ttk.Button(f3, text="执行拉群",
                   command=self._run_group).pack(side=tk.LEFT, padx=6)
        ttk.Button(f3, text="停止",
                   command=self._stop_group).pack(side=tk.LEFT, padx=6)
        self.grouped_var = tk.StringVar(value="已拉群: 0")
        ttk.Label(f3, textvariable=self.grouped_var,
                  font=("", 10)).pack(side=tk.RIGHT, padx=6)

        # === 日志区 ===
        lf = ttk.LabelFrame(main, text="日志", padding=6)
        lf.pack(fill=tk.BOTH, expand=True, pady=4)
        self.log_text = scrolledtext.ScrolledText(
            lf, height=16, state=tk.DISABLED, font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main, textvariable=self.status_var,
                  font=("", 9)).pack(anchor=tk.W)

        # 重定向 stdout/stderr，捕获所有 print 和异常到日志
        sys.stdout = StdoutRedirector(self._log, sys.__stdout__)
        sys.stderr = StdoutRedirector(
            lambda m: self._log(f"[ERROR] {m}"), sys.__stderr__)

    def _log(self, msg, level='info'):
        """写入 GUI 日志区 + 文件日志"""
        # 文件日志
        if level == 'error':
            logger.error(msg)
        elif level == 'warning':
            logger.warning(msg)
        else:
            logger.info(msg)
        # GUI 日志区（线程安全）
        def _do():
            self.log_text.config(state=tk.NORMAL)
            self.log_text.insert(tk.END, msg + "\n")
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)
        if threading.current_thread() is threading.main_thread():
            _do()
        else:
            self.root.after(0, _do)

    def _log_exception(self, context: str, exc: Exception):
        """记录异常的完整堆栈到文件日志，GUI 只显示摘要"""
        tb = traceback.format_exception(type(exc), exc, exc.__traceback__)
        full = "".join(tb)
        logger.error(f"{context}: {exc}\n{full}")
        self._log(f"  异常: {exc}", level='error')

    def _get_added_today(self) -> int:
        uid = self.current_userid.get()
        return self.added_today.get(uid, 0) if uid else 0

    def _update_count(self):
        self.count_var.set(f"已加 {self._get_added_today()}/{self.daily_limit_var.get()}")
        self.pending_var.set(f"待申请: {len(self.pending_records)}")

    def _check_userid(self) -> str:
        """检查是否已选择操作微信，返回 userid 或空字符串"""
        uid = self.current_userid.get()
        if not uid:
            messagebox.showwarning("提示", "请先选择操作微信")
        return uid

    # ========== 全局控制 ==========

    def _stop_all(self):
        self.stop_all_flag = True
        self.running_batch = False
        self.running_poll = False
        self.running_group = False
        if self.wecom_flow:
            self.wecom_flow.stopped = True
        if self.group_flow:
            self.group_flow.stopped = True
        if self.poll_svc:
            self.poll_svc.stop()
        self._log("[全局] 已发送终止信号")
        self.status_var.set("已终止")
        self.global_status.set("已终止")
        self.poll_status.set("已停止")

    def _stop_batch(self):
        self.running_batch = False
        if self.wecom_flow:
            self.wecom_flow.stopped = True
        self._log("[Step1] 停止批量添加")

    def _run_all(self):
        """一键执行: Step1+Step2 并行 → Step3"""
        uid = self._check_userid()
        if not uid:
            return
        if self.stop_all_flag:
            self.stop_all_flag = False
        self._log("=" * 40)
        self._log("[一键执行] Step1+Step2 并行 → Step3")
        self.global_status.set("执行中...")
        self.status_var.set("一键执行中...")

        def pipeline():
            # Step1: 读取飞书 + 批量加好友（后台线程）
            self._log("[一键] Step1 读取飞书...")
            self._fetch_phones_sync()
            if self.stop_all_flag:
                self._log("[一键] 已终止"); return

            # 并行启动 Step1 批量添加 + Step2 轮询
            step1_done = threading.Event()
            def step1_worker():
                if self.pending_records:
                    self._log("[一键] Step1 批量添加...")
                    self._batch_add_sync()
                step1_done.set()

            # 启动 Step2 持续轮询
            self._start_poll()

            # 启动 Step1 批量添加
            t1 = threading.Thread(target=step1_worker, daemon=True)
            t1.start()

            # 等 Step1 完成
            step1_done.wait()
            if self.stop_all_flag:
                self._log("[一键] 已终止"); return
            self._log("[一键] Step1 完成，Step2 继续轮询中")

            # Step3: 刷新话术 + 启动拉群监听
            self._log("[一键] Step3 启动拉群监听...")
            self._refresh_msg_sync()
            if self.stop_all_flag:
                self._log("[一键] 已终止"); return
            self.running_group = True
            self._run_group_sync()

            self._log("[一键执行] 完成")
            self.global_status.set("完成")
            self.status_var.set("就绪")

        threading.Thread(target=pipeline, daemon=True).start()

    # ========== Step1 加好友 ==========

    def _ensure_wecom_flow(self):
        if not self.wecom_flow:
            self.wecom_flow = WeComFlow(self.config)

    def _run_step1(self):
        """一键执行 Step1: 读取飞书 → 批量添加"""
        if not self._check_userid():
            return
        self._log("[Step1] 一键执行...")
        def worker():
            self._fetch_phones_sync()
            if self.stop_all_flag:
                return
            if self.pending_records:
                self._batch_add_sync()
            self._log("[Step1] 一键执行完成")
        threading.Thread(target=worker, daemon=True).start()

    def _fetch_phones_sync(self):
        if not self.feishu:
            self._log("[Step1] 未配置飞书凭证"); return
        sources = self.config.get('add_friend', {}).get('sources', [])
        self.pending_records = []
        remaining = self.daily_limit_var.get() - self._get_added_today()
        for src in sources:
            if remaining <= 0 or self.stop_all_flag:
                break
            recs = self.feishu.get_pending_phones(
                src['app_token'], src['table_id'], limit=remaining)
            self._log(f"  {src.get('name', '?')}: {len(recs)} 条")
            for r in recs:
                self._log(f"    - {r.get('name', '?')} ({r['phone']})")
            self.pending_records.extend(recs)
            remaining -= len(recs)
        self._log(f"[Step1] 共 {len(self.pending_records)} 条待申请")
        self._update_count()

    def _fetch_phones(self):
        self._log("[Step1] 读取飞书待申请...")
        threading.Thread(
            target=self._fetch_phones_sync, daemon=True).start()

    def _batch_add_sync(self):
        if not self.pending_records:
            return
        self._ensure_wecom_flow()
        self.wecom_flow.stopped = False
        self.running_batch = True
        uid = self.current_userid.get()
        while (self.pending_records
               and self._get_added_today() < self.daily_limit_var.get()
               and self.running_batch
               and not self.stop_all_flag):
            rec = self.pending_records.pop(0)
            phone, name = rec['phone'], rec.get('name', rec['phone'])
            self._log(f"  添加: {name} ({phone})")
            self._update_count()
            try:
                result = self.wecom_flow.add_friend(phone)
                if result == 'ok':
                    self.added_today[uid] = self.added_today.get(uid, 0) + 1
                    self._update_count()
                    self.feishu.mark_applied(rec)
                    self.feishu.write_wecom_userid(
                        rec['app_token'], rec['table_id'],
                        rec['record_id'], uid)
                    self._log(f"  成功+回写")
                elif result == 'already':
                    self._log(f"  已是好友，跳过: {name}")
                    self.feishu.update_field(
                        rec['app_token'], rec['table_id'],
                        rec['record_id'], "已申请", "已添加")
                    self.feishu.update_field(
                        rec['app_token'], rec['table_id'],
                        rec['record_id'], "已通过", "-")
                    self.feishu.write_wecom_userid(
                        rec['app_token'], rec['table_id'],
                        rec['record_id'], uid)
                else:
                    self._log(f"  失败: {name}")
            except Exception as e:
                self._log_exception("Step1 添加好友", e)
        self.running_batch = False
        self._log("[Step1] 批量完成")

    def _batch_add(self):
        if not self._check_userid():
            return
        if not self.pending_records:
            self._log("[Step1] 无待申请，请先读取飞书"); return
        self._log("[Step1] 开始批量添加...")
        threading.Thread(
            target=self._batch_add_sync, daemon=True).start()

    # ========== Step2 轮询 ==========

    def _init_poll_svc(self):
        if not self.poll_svc:
            self.poll_svc = PollService(
                self.config, feishu=self.feishu)

    def _start_poll(self):
        if self.running_poll:
            self._log("[Step2] 已在轮询中"); return
        self._init_poll_svc()
        self.running_poll = True
        self.poll_status.set("轮询中...")
        self._log("[Step2] 开始轮询...")

        def worker():
            self.poll_svc._running = True
            poll_count = 0
            while self.running_poll and not self.stop_all_flag:
                try:
                    poll_count += 1
                    self.poll_status.set(
                        f"轮询中 #{poll_count}")
                    new = self.poll_svc.poll_once()
                    if new:
                        self.new_friends_count += len(new)
                        self.new_friends_var.set(
                            f"已通过: {self.new_friends_count}")
                        names = [r.get('name', '?') for r in new]
                        self._log(
                            f"[Step2] 检测到 {len(new)} 个好友通过: {', '.join(names)}")
                except Exception as e:
                    self._log_exception("Step2 轮询", e)
                for _ in range(self.poll_svc.interval):
                    if not self.running_poll or self.stop_all_flag:
                        break
                    time.sleep(1)
            self.poll_status.set("已停止")
            self._log("[Step2] 轮询已停止")
        threading.Thread(target=worker, daemon=True).start()

    def _stop_poll(self):
        self.running_poll = False
        if self.poll_svc:
            self.poll_svc.stop()
        self.poll_status.set("已停止")
        self._log("[Step2] 停止轮询")

    # ========== Step3 拉群 ==========

    def _run_step3(self):
        """一键执行 Step3: 刷新话术 → 启动拉群监听"""
        if not self._check_userid():
            return
        if self.running_group:
            self._log("[Step3] 已在监听中"); return
        self._log("[Step3] 一键执行...")
        self.running_group = True
        threading.Thread(
            target=self._run_group_sync,
            daemon=True).start()

    def _refresh_msg_sync(self):
        try:
            text, fpath = fetch_message(
                self.config, save_dir=ROOT / 'step3' / 'attachments')
            if text:
                self.message_text = text
                self.send_file = fpath
                self._log(f"[Step3] 话术内容:")
                self._log(f"  {text}")
                if fpath:
                    fname = Path(fpath).name
                    self._log(f"[Step3] 附件: {fname}")
                else:
                    self._log("[Step3] 无附件")
            else:
                self._log("[Step3] 无有效话术")
        except Exception as e:
            self._log_exception("Step3 刷新话术", e)

    def _refresh_msg(self):
        self._log("[Step3] 读取话术...")
        threading.Thread(
            target=self._refresh_msg_sync, daemon=True).start()

    def _stop_group(self):
        self.running_group = False
        if self.group_flow:
            self.group_flow.stopped = True
        self._log("[Step3] 停止监听")

    def _run_group_sync(self):
        """持续监听飞书待拉群记录"""
        if not self.group_flow:
            self.group_flow = GroupFlow(self.config)
        self.group_flow.stopped = False
        interval = self.config.get(
            'group', {}).get('poll_interval', 30)

        # 首次启动先刷新话术
        if not self.message_text:
            self._refresh_msg_sync()

        self._log(f"[Step3] 开始监听，间隔 {interval}s")
        while self.running_group and not self.stop_all_flag:
            try:
                self._group_process_once()
            except Exception as e:
                self._log_exception("Step3 监听", e)
            # 可中断等待
            for _ in range(interval):
                if not self.running_group \
                        or self.stop_all_flag:
                    break
                time.sleep(1)
        self._log("[Step3] 监听已停止")

    def _group_process_once(self):
        """从飞书读取待拉群记录并逐个处理"""
        if not self.feishu:
            return
        uid = self.current_userid.get()
        sources = self.config.get(
            'add_friend', {}).get('sources', [])
        pending = []
        for src in sources:
            recs = self.feishu.get_pending_group(
                src['app_token'], src['table_id'],
                wecom_userid=uid)
            pending.extend(recs)
        if not pending:
            return
        self._log(
            f"[Step3] 发现 {len(pending)} 个待拉群")
        for rec in pending:
            if self.stop_all_flag \
                    or not self.running_group:
                break
            name = rec.get('name', '未知')
            search_name = rec.get('wecom_name') or name
            self._log(f"  拉群: {name} (搜索: {search_name})")
            try:
                ok = self.group_flow.create_group(
                    search_name, self.message_text,
                    self.send_file)
                self._log(
                    f"  {'成功' if ok else '失败'}")
                if ok:
                    self.grouped_count += 1
                    self.grouped_var.set(
                        f"已拉群: {self.grouped_count}")
                    self.feishu.mark_grouped(
                        rec['app_token'],
                        rec['table_id'],
                        rec['record_id'])
            except Exception as e:
                self._log_exception("Step3 拉群", e)

    def _run_group(self):
        if not self._check_userid():
            return
        if self.running_group:
            self._log("[Step3] 已在监听中")
            return
        self.running_group = True
        self._log("[Step3] 启动拉群监听...")
        threading.Thread(
            target=self._run_group_sync,
            daemon=True).start()

    def run(self):
        # Step2 启动时自动开始轮询
        self.root.after(500, self._start_poll)
        self.root.mainloop()


if __name__ == '__main__':
    app = MainApp()
    app.run()
