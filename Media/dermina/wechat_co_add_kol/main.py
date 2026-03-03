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
from tkinter import ttk, scrolledtext, messagebox, filedialog
from pathlib import Path

# Windows DPI 感知 — 必须与 step1/window.py 一致 (Per-Monitor)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()

# frozen (PyInstaller) 兼容
if getattr(sys, 'frozen', False):
    ROOT = Path(sys.executable).parent
    INTERNAL = ROOT / "_internal"
else:
    ROOT = Path(__file__).parent
    INTERNAL = ROOT

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(INTERNAL))
sys.path.insert(0, str(INTERNAL / "step1"))  # step1/flow.py 包含 WeComFlow
# step1_uia 和 step3_uia 用完整包名导入，不需要加入 sys.path

# 记录导入错误到文件
_import_errors = []

if getattr(sys, 'frozen', False):
    # PyInstaller frozen 模式：模块已打包，直接 import
    from flow import WeComFlow
    # 检查 step3_uia 目录是否存在
    _step3_uia_dir = Path(sys.executable).parent / "_internal" / "step3_uia"
    _import_errors.append(f"step3_uia dir exists: {_step3_uia_dir.exists()}, path: {_step3_uia_dir}")
    if _step3_uia_dir.exists():
        _import_errors.append(f"step3_uia contents: {list(_step3_uia_dir.glob('*'))}")
    # Step1 UIA 版本
    try:
        from step1_uia.flow import WeComFlowUIA
        _import_errors.append(f"WeComFlowUIA 导入成功: {WeComFlowUIA}")
    except Exception as e:
        import traceback
        _import_errors.append(f"Step1 UIA 导入失败: {type(e).__name__}: {e}")
        WeComFlowUIA = None
    # Step3 UIA 版本
    try:
        from step3_uia.flow import GroupFlowUIA
        _import_errors.append(f"GroupFlowUIA 导入成功: {GroupFlowUIA}")
    except Exception as e:
        import traceback
        _import_errors.append(f"Step3 UIA 导入失败: {type(e).__name__}: {e}")
        GroupFlowUIA = None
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

    # UIA 版本
    try:
        _step1_uia_flow = _import_from(
            "step1_uia_flow", ROOT / "step1_uia" / "flow.py")
        WeComFlowUIA = _step1_uia_flow.WeComFlowUIA
    except Exception:
        WeComFlowUIA = None

    # Step3 UIA 版本
    try:
        _step3_uia_flow = _import_from(
            "step3_uia_flow", ROOT / "step3_uia" / "flow.py")
        GroupFlowUIA = _step3_uia_flow.GroupFlowUIA
    except Exception:
        GroupFlowUIA = None

from feishu_client import FeishuClient
from step2.poll_contacts import PollService, IPNotWhitelistedError
from step3.flow import GroupFlow
from step3.feishu import fetch_message
from updater import Updater
from reporter import Reporter


def load_config() -> dict:
    cfg_path = ROOT / 'config.yaml'
    with open(cfg_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


# ========== 日志系统 ==========

LOG_DIR = ROOT / 'logs'
LOG_DIR.mkdir(exist_ok=True)

# 单日志文件，客户只需发送这一个文件即可排查问题
_log_file = LOG_DIR / "wecom_bot.log"

# 启动时轮转：超过 1MB 备份旧日志，最多保留 1 个备份
_log_bak = LOG_DIR / "wecom_bot.log.1"
try:
    if _log_file.exists() and _log_file.stat().st_size > 1_000_000:
        if _log_bak.exists():
            _log_bak.unlink()
        _log_file.rename(_log_bak)
except Exception:
    pass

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

# 版本号
_ver_file = ROOT / "version.txt"
_app_ver = _ver_file.read_text(encoding="utf-8").strip() if _ver_file.exists() else "unknown"
logger.info(f"版本: v{_app_ver}")
logger.info(f"Python {sys.version}")
logger.info(f"ROOT: {ROOT}")
logger.info(f"frozen: {getattr(sys, 'frozen', False)}")
logger.info(f"日志文件: {_log_file}")

# 记录导入错误
if _import_errors:
    for _err in _import_errors:
        logger.warning(f"[导入失败] {_err}")

# 屏幕 & DPI
try:
    _user32 = ctypes.windll.user32
    _sw, _sh = _user32.GetSystemMetrics(0), _user32.GetSystemMetrics(1)
    _dpi = _user32.GetDpiForSystem()
    _scale = round(_dpi / 96 * 100)
    logger.info(f"屏幕: {_sw}x{_sh}, DPI: {_dpi} ({_scale}%)")
except Exception:
    pass

# 模板文件完整性检查
if getattr(sys, 'frozen', False):
    _tpl_dir = Path(sys._MEIPASS) / "step1" / "templates"
else:
    _tpl_dir = ROOT / "step1" / "templates"
_required_tpls = [
    "btn_contacts.png", "btn_new_customer.png",
    "btn_search_input.zip", "btn_add.png",
    "btn_send.png", "btn_add_contact.png",
]
_missing = [t for t in _required_tpls if not (_tpl_dir / t).exists()]
if _missing:
    logger.warning(f"模板缺失! 目录: {_tpl_dir}")
    logger.warning(f"缺失文件: {_missing}")
else:
    logger.info(f"模板完整 ({len(_required_tpls)} 个), 目录: {_tpl_dir}")

# config.yaml 摘要 + 自动迁移旧 report 配置
try:
    _cfg_tmp = load_config()
    _uids = _cfg_tmp.get('poll', {}).get('watch_userids', [])
    _sources = _cfg_tmp.get('add_friend', {}).get('sources', [])
    _src_names = [s.get('name', '?') for s in _sources]
    logger.info(f"配置: userids={_uids}, sources={_src_names}")
    _has_feishu = bool(_cfg_tmp.get('feishu', {}).get('app_id'))
    _has_report = bool(_cfg_tmp.get('report', {}).get('github_token'))
    # 迁移旧的 SMTP 配置到 GitHub Issue 方案
    _rpt = _cfg_tmp.get('report', {})
    if _rpt.get('smtp_host') and not _rpt.get('github_token'):
        _cfg_tmp['report'] = {
            'github_token': 'github_pat_11ATOLI4Q0S2elvg30MgkK_'
            '0qNKJyT0f50BnaZ84o4LN53K9ZN5q5wDXYF47r3P3'
            'nl3ALRZNB3gDz63Mkd'
        }
        _cfg_path = ROOT / 'config.yaml'
        with open(_cfg_path, 'w', encoding='utf-8') as _f:
            yaml.dump(_cfg_tmp, _f, allow_unicode=True,
                      default_flow_style=False, sort_keys=False)
        _has_report = True
        logger.info("已自动迁移 report 配置（SMTP → GitHub Issue）")
    logger.info(f"功能: feishu={_has_feishu}, report={_has_report}")
except Exception as e:
    logger.warning(f"读取配置摘要失败: {e}")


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

        # 版本号 + 检查更新
        self.updater = Updater(ROOT, log_func=self._log)
        local_ver = self.updater.get_local_version()
        ttk.Button(ctrl, text="检查更新",
                   command=self._check_update).pack(side=tk.RIGHT, padx=2)
        self.ver_label = tk.StringVar(value=f"v{local_ver}")
        ttk.Label(ctrl, textvariable=self.ver_label,
                  font=("", 9)).pack(side=tk.RIGHT, padx=2)

        # 报告问题
        self.reporter = Reporter(self.config, ROOT, log_func=self._log)
        ttk.Button(ctrl, text="报告问题",
                   command=self._report_issue).pack(side=tk.RIGHT, padx=2)
        ttk.Button(ctrl, text="UIA调试",
                   command=self._debug_uia).pack(side=tk.RIGHT, padx=2)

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
            # 根据配置选择 UIA 或图像匹配方案
            use_uia = self.config.get('wecom', {}).get('use_uia', False)
            if use_uia and WeComFlowUIA:
                self._log("[Step1] 使用 UIA 控件定位方案")
                self.wecom_flow = WeComFlowUIA(self.config)
            else:
                self._log("[Step1] 使用图像匹配方案")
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
            try:
                recs = self.feishu.get_pending_phones(
                    src['app_token'], src['table_id'],
                    limit=remaining)
            except Exception as e:
                self._log_exception(
                    f"Step1 读取飞书({src.get('name', '?')})", e)
                continue
            self._log(f"  {src.get('name', '?')}: {len(recs)} 条")
            for r in recs:
                self._log(
                    f"    - {r.get('name', '?')} ({r['phone']})")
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
                result, nickname = self.wecom_flow.add_friend(phone)
                if result == 'ok':
                    self.added_today[uid] = self.added_today.get(uid, 0) + 1
                    self._update_count()
                    self.feishu.mark_applied(rec)
                    self.feishu.write_wecom_userid(
                        rec['app_token'], rec['table_id'],
                        rec['record_id'], uid)
                    # 写入搜索昵称（供 Step2 匹配）
                    if nickname:
                        self.feishu.update_field(
                            rec['app_token'], rec['table_id'],
                            rec['record_id'],
                            "搜索昵称", nickname)
                    self._log(f"  成功+回写"
                              f" 昵称={nickname or '未提取'}")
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
                    # 显示具体错误信息
                    error_msg = ''
                    if hasattr(self.wecom_flow, 'last_error') and self.wecom_flow.last_error:
                        error_msg = f" ({self.wecom_flow.last_error})"
                    self._log(f"  失败: {name}{error_msg}")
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
                except IPNotWhitelistedError as e:
                    self._log(f"[Step2] IP 不在白名单: {e.ip}", level='error')
                    self.running_poll = False
                    self.poll_status.set("IP 未授权")
                    _ip = e.ip  # 避免 lambda 闭包引用被回收的 e
                    self.root.after(0, lambda: self._show_ip_guide(_ip))
                    return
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

    def _show_ip_guide(self, ip: str):
        """弹窗引导客户添加 IP 白名单"""
        msg = (
            f"当前电脑的公网 IP 是：\n\n"
            f"    {ip}\n\n"
            f"请将此 IP 添加到企业微信管理后台的白名单中：\n\n"
            f"1. 打开 企业微信管理后台\n"
            f"    https://work.weixin.qq.com/wework_admin/frame\n"
            f"2. 应用管理 → 找到本应用 → 企业可信IP\n"
            f"3. 将上面的 IP 添加进去\n"
            f"4. 保存后重新点击「开始轮询」\n\n"
            f"注意：家庭宽带 IP 可能会变化，"
            f"如果再次报错需要重新添加。"
        )
        # 复制 IP 到剪贴板
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(ip)
        except Exception:
            pass
        messagebox.showwarning("IP 白名单配置", msg)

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
            # 根据配置选择 UIA 或图像方案
            use_uia = self.config.get('wecom', {}).get('use_uia', False)
            self._log(f"[Step3] use_uia={use_uia}, GroupFlowUIA={GroupFlowUIA}")
            if use_uia and GroupFlowUIA:
                self._log("[Step3] 使用 UIA 控件定位方案")
                self.group_flow = GroupFlowUIA(self.config)
            else:
                self._log("[Step3] 使用图像匹配方案")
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

    # ========== 更新 ==========

    def _check_update(self):
        """用户点击 [检查更新]"""
        self._log("[更新] 检查中...")
        threading.Thread(target=self._check_update_sync,
                         daemon=True).start()

    def _check_update_sync(self):
        info = self.updater.check_update()
        if not info:
            self._log("[更新] 已是最新版本")
            self.root.after(0, lambda: messagebox.showinfo(
                "检查更新", "已是最新版本"))
            return
        ver = info["version"]
        body = info.get("body", "") or "无更新说明"
        self._log(f"[更新] 发现新版本 v{ver}")
        # 在主线程弹确认框
        self.root.after(0, lambda: self._confirm_update(info))

    def _confirm_update(self, info):
        ver = info["version"]
        body = info.get("body", "") or ""
        msg = f"发现新版本 v{ver}\n\n{body}\n\n是否立即更新？"
        if messagebox.askyesno("发现新版本", msg):
            self._log(f"[更新] 开始下载 v{ver}...")
            threading.Thread(
                target=self.updater.download_and_apply,
                args=(info["download_url"],),
                daemon=True,
            ).start()

    def _check_update_bg(self):
        """启动时后台静默检查"""
        def worker():
            info = self.updater.check_update()
            if info:
                ver = info["version"]
                self.root.after(0, lambda: self.status_var.set(
                    f"有新版本 v{ver} 可用，点击 [检查更新]"))
        threading.Thread(target=worker, daemon=True).start()

    # ========== 报告问题 ==========

    def _report_issue(self):
        """弹窗让用户输入问题描述+截图，后台发送邮件"""
        if not self.reporter.configured:
            messagebox.showwarning("报告问题", "未配置邮件，请联系开发者")
            return

        dlg = tk.Toplevel(self.root)
        dlg.title("报告问题")
        dlg.geometry("450x360")
        dlg.transient(self.root)
        dlg.grab_set()

        ttk.Label(dlg, text="请简要描述遇到的问题:").pack(
            padx=10, pady=(10, 4), anchor=tk.W)
        txt = tk.Text(dlg, height=6, width=50)
        txt.pack(padx=10, pady=4, fill=tk.X)

        images = []
        img_label = tk.StringVar(value="截图: 无")

        def _add_file():
            paths = filedialog.askopenfilenames(
                parent=dlg, title="选择截图",
                filetypes=[("图片", "*.png *.jpg *.jpeg *.bmp")])
            for p in paths:
                images.append(Path(p))
            img_label.set(f"截图: {len(images)} 张")

        def _paste_clipboard(event=None):
            try:
                from PIL import ImageGrab
                im = ImageGrab.grabclipboard()
                if im:
                    tmp = Path(self.reporter.root / "logs"
                               / f"paste_{len(images)+1}.png")
                    im.save(tmp)
                    images.append(tmp)
                    img_label.set(f"截图: {len(images)} 张")
                    self._log("[报告] 已粘贴剪贴板截图")
            except Exception:
                pass

        def on_send():
            desc = txt.get("1.0", tk.END).strip()
            imgs = list(images)
            dlg.destroy()
            self._log("[报告] 正在发送...")
            threading.Thread(
                target=self._send_report_sync,
                args=(desc, imgs), daemon=True).start()

        # 第一行：发送按钮
        send_frame = ttk.Frame(dlg)
        send_frame.pack(fill=tk.X, padx=10, pady=(8, 4))
        ttk.Button(send_frame, text="  发 送  ",
                   command=on_send).pack(side=tk.LEFT)

        # 第二行：截图按钮
        img_frame = ttk.Frame(dlg)
        img_frame.pack(fill=tk.X, padx=10, pady=(0, 8))
        ttk.Button(img_frame, text="粘贴截图",
                   command=_paste_clipboard).pack(side=tk.LEFT)
        ttk.Button(img_frame, text="选择图片",
                   command=_add_file).pack(side=tk.LEFT, padx=4)
        ttk.Label(img_frame, textvariable=img_label).pack(
            side=tk.LEFT, padx=4)
        dlg.bind("<Control-v>", _paste_clipboard)

    def _send_report_sync(self, description: str,
                          images: list = None):
        try:
            ok = self.reporter.send_report(description, images)
        except Exception as e:
            self._log_exception("报告发送", e)
            ok = False
        # 清理粘贴的临时截图
        for img in (images or []):
            if img.name.startswith("paste_"):
                img.unlink(missing_ok=True)
        if ok:
            self.root.after(0, lambda: messagebox.showinfo(
                "报告问题", "已发送，感谢反馈！"))
        else:
            self.root.after(0, lambda: messagebox.showerror(
                "报告问题", "发送失败，请检查网络或联系开发者"))

    # ========== UIA 调试 ==========

    def _debug_uia(self):
        """扫描企业微信 UIA 控件树，输出到日志"""
        self._log("[UIA调试] 开始扫描...")
        threading.Thread(target=self._debug_uia_sync, daemon=True).start()

    def _debug_uia_sync(self):
        import ctypes
        import win32gui
        try:
            from pywinauto import Application
        except ImportError:
            self._log("[UIA调试] pywinauto 未安装")
            return

        # 1. 找企业微信主窗口
        hwnd = win32gui.FindWindow('WeWorkWindow', None)
        if not hwnd:
            self._log("[UIA调试] 未找到企业微信窗口")
            return

        rect = win32gui.GetWindowRect(hwnd)
        logger.info(f"[UIA调试] 企业微信主窗口 hwnd={hwnd}, 位置={rect}")

        # 2. 激活窗口
        user32 = ctypes.windll.user32
        user32.ShowWindow(hwnd, 9)
        user32.BringWindowToTop(hwnd)
        user32.keybd_event(0x12, 0, 0, 0)
        user32.keybd_event(0x12, 0, 2, 0)
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.5)

        # 点击窗口中心
        cx = (rect[0] + rect[2]) // 2
        cy = (rect[1] + rect[3]) // 2
        user32.SetCursorPos(cx, cy)
        user32.mouse_event(2, 0, 0, 0, 0)
        user32.mouse_event(4, 0, 0, 0, 0)
        time.sleep(1)

        # 3. 连接主窗口 UIA
        try:
            app = Application(backend='uia').connect(handle=hwnd)
            win = app.window(handle=hwnd)
        except Exception as e:
            self._log(f"[UIA调试] 连接主窗口失败: {e}")
            return

        # 4. 扫描主窗口控件
        main_controls = []
        for ctrl in win.iter_descendants():
            try:
                name = ctrl.element_info.name
                ctype = ctrl.element_info.control_type
                r = ctrl.rectangle()
                if name:
                    main_controls.append((name, ctype, f"({r.left},{r.top},{r.right},{r.bottom})"))
                    # 所有控件写入日志文件
                    logger.debug(f"[UIA主窗口] {name} | {ctype} | ({r.left},{r.top},{r.right},{r.bottom})")
            except:
                pass

        # 5. 查找"发起群聊"弹窗
        dialog_hwnd = win32gui.FindWindow('weWorkSelectUser', None)
        dialog_controls = []
        if dialog_hwnd:
            logger.info(f"[UIA调试] 发起群聊弹窗 hwnd={dialog_hwnd}")
            # 激活弹窗
            user32.ShowWindow(dialog_hwnd, 9)
            user32.SetForegroundWindow(dialog_hwnd)
            time.sleep(0.5)

            # 点击弹窗中心触发控件树暴露
            dialog_rect = win32gui.GetWindowRect(dialog_hwnd)
            dcx = (dialog_rect[0] + dialog_rect[2]) // 2
            dcy = (dialog_rect[1] + dialog_rect[3]) // 2
            user32.SetCursorPos(dcx, dcy)
            user32.mouse_event(2, 0, 0, 0, 0)
            user32.mouse_event(4, 0, 0, 0, 0)
            time.sleep(1)

            try:
                dialog_app = Application(backend='uia').connect(handle=dialog_hwnd)
                dialog_win = dialog_app.window(handle=dialog_hwnd)

                for ctrl in dialog_win.descendants():
                    try:
                        name = ctrl.element_info.name
                        ctype = ctrl.element_info.control_type
                        r = ctrl.rectangle()
                        if name:
                            dialog_controls.append((name, ctype, f"({r.left},{r.top},{r.right},{r.bottom})"))
                            # 所有控件写入日志文件
                            logger.debug(f"[UIA弹窗] {name} | {ctype} | ({r.left},{r.top},{r.right},{r.bottom})")
                    except:
                        pass
            except Exception as e:
                logger.error(f"[UIA调试] 连接弹窗失败: {e}")
        else:
            logger.info("[UIA调试] 未找到发起群聊弹窗")

        # 6. 前端显示摘要
        self._log(f"[UIA调试] 主窗口控件数: {len(main_controls)}")
        if dialog_controls:
            self._log(f"[UIA调试] 弹窗控件数: {len(dialog_controls)}")

        # 7. 检查关键控件是否存在
        all_controls = main_controls + dialog_controls
        all_names = [name.lower() for name, _, _ in all_controls]

        required_controls = {
            'con_op': '消息按钮',
            'searchedit': '搜索框',
            'add_user_button': '邀请入群按钮',
            'okbtn': '完成按钮',
            'cancelbtn': '取消按钮'
        }

        missing = []
        found = []
        for ctrl_name, desc in required_controls.items():
            if ctrl_name.lower() in all_names:
                found.append(f"{desc}({ctrl_name})")
            else:
                missing.append(f"{desc}({ctrl_name})")

        if found:
            self._log(f"[UIA调试] 已找到: {', '.join(found)}")
        if missing:
            self._log(f"[UIA调试] 缺失: {', '.join(missing)}")
            self._log("[UIA调试] 提示: 缺失的控件可能需要手动触发暴露（点击窗口/使用影刀识别）")

        self._log("[UIA调试] 扫描完成，详细日志已写入 logs/wecom_bot.log")

    def run(self):
        # Step2 启动时自动开始轮询
        self.root.after(500, self._start_poll)
        # 启动后 2 秒静默检查更新
        self.root.after(2000, self._check_update_bg)
        self.root.mainloop()


if __name__ == '__main__':
    app = MainApp()
    app.run()
