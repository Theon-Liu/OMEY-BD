"""问题报告模块 — 通过 GitHub Issue 提交日志"""
import base64
import logging
import requests
from pathlib import Path

logger = logging.getLogger("wecom_bot.reporter")

REPO = "Theon-Liu/OMEY-BD"
MIRRORS = ["https://ghfast.top/", "https://gh-proxy.com/"]


class Reporter:
    def __init__(self, config: dict, root_dir: Path, log_func=None):
        cfg = config.get("report", {})
        self.token = cfg.get("github_token", "")
        self.root = root_dir
        self._log = log_func or (lambda m, **kw: None)

    @property
    def configured(self) -> bool:
        return bool(self.token)

    def _post_with_mirrors(self, url, **kwargs):
        """依次尝试镜像，最后直连"""
        kwargs.setdefault("timeout", 30)
        urls = [m + url for m in MIRRORS] + [url]
        last_err = None
        for u in urls:
            try:
                resp = requests.post(u, **kwargs)
                if resp.status_code < 500:
                    return resp
            except Exception as e:
                last_err = e
                logger.debug(f"镜像失败 {u}: {e}")
        raise last_err or Exception("所有镜像均不可用")

    def send_report(self, description: str = "",
                    images: list[Path] | None = None) -> bool:
        """创建 GitHub Issue 附带日志内容"""
        if not self.configured:
            self._log("[报告] 未配置 github_token")
            return False

        log_file = self.root / "logs" / "wecom_bot.log"
        if not log_file.exists():
            self._log("[报告] 日志文件不存在")
            return False

        # 版本号
        ver_file = self.root / "version.txt"
        version = "unknown"
        if ver_file.exists():
            version = ver_file.read_text(encoding="utf-8").strip()

        # 读取日志（最后 500 行）
        try:
            lines = log_file.read_text(
                encoding="utf-8", errors="replace").splitlines()
            log_tail = "\n".join(lines[-500:])
        except Exception as e:
            self._log(f"[报告] 读取日志失败: {e}", level="error")
            return False

        # 构建 Issue body
        body = f"**版本**: v{version}\n\n"
        if description:
            body += f"**问题描述**:\n{description}\n\n"
        body += "<details><summary>日志（最后500行）</summary>\n\n"
        body += f"```\n{log_tail}\n```\n\n</details>\n"

        # 截图转 base64 内嵌
        for i, img_path in enumerate(images or []):
            try:
                img_b64 = base64.b64encode(
                    img_path.read_bytes()).decode()
                body += (f"\n**截图 {i+1}**:\n"
                         f"![screenshot_{i+1}]"
                         f"(data:image/png;base64,{img_b64})\n")
            except Exception:
                pass

        # 创建 Issue
        api_url = (f"https://api.github.com/repos/{REPO}/issues")
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github.v3+json",
        }
        payload = {
            "title": f"[报告] v{version} 问题反馈",
            "body": body,
            "labels": ["bug-report"],
        }

        try:
            # API 直连（镜像不支持 API 代理）
            resp = requests.post(
                api_url, json=payload, headers=headers, timeout=30)
            if resp.status_code in (201, 200):
                url = resp.json().get("html_url", "")
                self._log(f"[报告] 提交成功: {url}")
                return True
            else:
                err = resp.json().get("message", resp.text[:200])
                self._log(f"[报告] 提交失败: {err}", level="error")
                return False
        except Exception as e:
            self._log(f"[报告] 提交失败: {e}", level="error")
            return False
