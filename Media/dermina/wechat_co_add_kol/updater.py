"""一键更新模块 — 从 GitHub Releases 检查并下载更新"""
import os
import sys
import zipfile
import logging
import requests
from pathlib import Path

logger = logging.getLogger("wecom_bot.updater")


class Updater:
    REPO = "Theon-Liu/OMEY-BD"
    API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
    # 国内 GitHub 加速镜像（按优先级）
    MIRRORS = ["https://ghfast.top/", "https://gh-proxy.com/"]

    def __init__(self, root_dir: Path, log_func=None):
        self.root = root_dir
        self._log = log_func or (lambda m, **kw: None)

    def get_local_version(self) -> str:
        vf = self.root / "version.txt"
        if vf.exists():
            return vf.read_text(encoding="utf-8").strip()
        return "0.0.0"

    def _request_with_mirrors(self, url: str, **kwargs) -> requests.Response:
        """依次尝试镜像代理，最后回退直连"""
        kwargs.setdefault("timeout", 15)
        urls = [mirror + url for mirror in self.MIRRORS] + [url]
        last_err = None
        for u in urls:
            try:
                resp = requests.get(u, **kwargs)
                if resp.status_code < 500:
                    return resp
            except Exception as e:
                last_err = e
                logger.debug(f"镜像失败 {u}: {e}")
        raise last_err or Exception("所有镜像均不可用")

    def check_update(self) -> dict | None:
        """检查 GitHub 最新 Release，返回 {version, download_url, body} 或 None"""
        try:
            # API 直连（镜像不支持 API 代理）
            resp = requests.get(
                self.API_URL,
                headers={"Accept": "application/vnd.github.v3+json"},
                timeout=15,
            )
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
        except Exception as e:
            logger.warning(f"检查更新失败: {e}")
            return None

        data = resp.json()
        remote_ver = data.get("tag_name", "").lstrip("v")
        local_ver = self.get_local_version()
        if not remote_ver or remote_ver == local_ver:
            return None

        if not self._is_newer(remote_ver, local_ver):
            return None

        # 找 zip asset
        download_url = None
        for asset in data.get("assets", []):
            if asset["name"].endswith(".zip"):
                download_url = asset["browser_download_url"]
                break

        if not download_url:
            return None

        return {
            "version": remote_ver,
            "download_url": download_url,
            "body": data.get("body", ""),
        }

    @staticmethod
    def _is_newer(remote: str, local: str) -> bool:
        """语义版本比较"""
        def _parts(v):
            try:
                return tuple(int(x) for x in v.split("."))
            except ValueError:
                return (0,)
        return _parts(remote) > _parts(local)

    def download_and_apply(self, download_url: str) -> bool:
        """下载 zip → 解压 → 生成替换 bat → 启动 bat → 退出"""
        tmp_dir = self.root / "_update_tmp"
        new_dir = tmp_dir / "new"
        zip_path = tmp_dir / "update.zip"

        # 清理旧临时目录
        if tmp_dir.exists():
            import shutil
            shutil.rmtree(tmp_dir, ignore_errors=True)
        tmp_dir.mkdir(parents=True)

        # 下载（镜像加速 + 直连回退）
        self._log("[更新] 正在下载...")
        urls = [m + download_url for m in self.MIRRORS] + [download_url]
        downloaded = False
        for url in urls:
            try:
                resp = requests.get(url, stream=True, timeout=120)
                resp.raise_for_status()
                with open(zip_path, "wb") as f:
                    for chunk in resp.iter_content(8192):
                        f.write(chunk)
                downloaded = True
                break
            except Exception as e:
                logger.debug(f"下载失败 {url}: {e}")
        if not downloaded:
            self._log("[更新] 所有下载源均失败", level="error")
            return False

        # 解压
        self._log("[更新] 正在解压...")
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(new_dir)
        except Exception as e:
            self._log(f"[更新] 解压失败: {e}", level="error")
            return False

        # 如果 zip 内有单层目录包裹，进入该目录
        items = list(new_dir.iterdir())
        if len(items) == 1 and items[0].is_dir():
            new_dir = items[0]

        # 生成替换 bat（robocopy 替代 xcopy，支持带引号路径排除文件）
        bat_path = self.root / "_update.bat"
        exe_name = "wecom_bot.exe"
        bat_content = f"""@echo off
echo 正在更新，请稍候...
timeout /t 2 /nobreak >nul
copy /y "{self.root}\\config.yaml" "{tmp_dir}\\config.yaml.bak" >nul 2>&1
xcopy /e /y "{new_dir}\\*" "{self.root}\\"
copy /y "{tmp_dir}\\config.yaml.bak" "{self.root}\\config.yaml" >nul 2>&1
del /q "{bat_path}"
start "" "{self.root}\\{exe_name}"
rmdir /s /q "{tmp_dir}"
"""
        bat_path.write_text(bat_content, encoding="gbk")

        self._log("[更新] 即将重启应用...")
        os.startfile(str(bat_path))
        # sys.exit 在子线程中只终止当前线程，用 os._exit 强制退出整个进程
        os._exit(0)
