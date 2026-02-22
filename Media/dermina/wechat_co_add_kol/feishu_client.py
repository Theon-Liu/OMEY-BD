"""飞书多维表格读写客户端

供 step1（读手机号/写已申请）、step3（写已通过拉群）、统一入口共用。
"""
import time
import requests
from datetime import datetime


class FeishuClient:
    """飞书多维表格 API 封装"""

    BASE = "https://open.feishu.cn/open-apis"

    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self._token = ""
        self._token_expires = 0

    def _get_token(self) -> str:
        now = time.time()
        if self._token and now < self._token_expires - 60:
            return self._token
        resp = requests.post(
            f"{self.BASE}/auth/v3/tenant_access_token/internal",
            json={"app_id": self.app_id,
                  "app_secret": self.app_secret},
            timeout=10)
        data = resp.json()
        self._token = data.get("tenant_access_token", "")
        self._token_expires = now + data.get("expire", 7200)
        return self._token

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._get_token()}"}

    def get_pending_phones(self, app_token: str, table_id: str,
                           limit: int = 100) -> list[dict]:
        """读取手机号非空 & 已申请为空的记录。

        使用 GET /records 逐页读取 + 客户端过滤。
        返回 [{"record_id": ..., "phone": ..., "name": ...}, ...]
        """
        url = (f"{self.BASE}/bitable/v1/apps/{app_token}"
               f"/tables/{table_id}/records")
        results = []
        page_token = None

        while True:
            params = {"page_size": 100}
            if page_token:
                params["page_token"] = page_token
            resp = requests.get(url, headers=self._headers(),
                                params=params, timeout=15)
            data = resp.json()
            if data.get("code") != 0:
                print(f"[飞书] 读取失败: {data.get('msg')}")
                break

            for item in data.get("data", {}).get("items", []):
                fields = item.get("fields", {})
                phone = self._text_val(fields.get("手机号", ""))
                applied = self._text_val(
                    fields.get("已申请", ""))
                if phone and not applied:
                    name = self._text_val(
                        fields.get("达人名称", ""))
                    results.append({
                        "record_id": item["record_id"],
                        "phone": phone,
                        "name": name,
                        "app_token": app_token,
                        "table_id": table_id,
                    })
                if len(results) >= limit:
                    return results

            if not data.get("data", {}).get("has_more"):
                break
            page_token = data["data"].get("page_token")

        return results

    @staticmethod
    def _text_val(raw) -> str:
        """提取飞书字段值（可能是纯文本或富文本数组）"""
        if isinstance(raw, list):
            return "".join(
                seg.get("text", "") for seg in raw).strip()
        if isinstance(raw, str):
            return raw.strip()
        return ""

    def update_field(self, app_token: str, table_id: str,
                     record_id: str, field_name: str,
                     value: str) -> bool:
        """更新单条记录的指定字段"""
        url = (f"{self.BASE}/bitable/v1/apps/{app_token}"
               f"/tables/{table_id}/records/{record_id}")
        resp = requests.put(
            url, headers=self._headers(),
            json={"fields": {field_name: value}},
            timeout=10)
        data = resp.json()
        if data.get("code") != 0:
            print(f"[飞书] 更新失败: {data.get('msg')}")
            return False
        return True

    def mark_applied(self, record: dict) -> bool:
        """在已申请字段写入当前时间"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        return self.update_field(
            record["app_token"], record["table_id"],
            record["record_id"], "已申请", now)

    def mark_grouped(self, app_token: str, table_id: str,
                     record_id: str) -> bool:
        """在已通过拉群字段写入当前时间"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        return self.update_field(
            app_token, table_id, record_id,
            "已通过拉群", now)

    def fetch_message_records(self, app_token: str,
                              table_id: str) -> list[dict]:
        """读取话术表全部记录（原始 items）"""
        url = (f"{self.BASE}/bitable/v1/apps/{app_token}"
               f"/tables/{table_id}/records")
        resp = requests.get(url, headers=self._headers(),
                            params={"page_size": 100},
                            timeout=15)
        data = resp.json()
        if data.get("code") != 0:
            print(f"[飞书] 话术读取失败: {data.get('msg')}")
            return []
        return data.get("data", {}).get("items", [])

    def download_file(self, file_token: str,
                      dest: str) -> bool:
        """下载飞书附件到本地"""
        url = (f"{self.BASE}/drive/v1/medias"
               f"/{file_token}/download")
        resp = requests.get(url, headers=self._headers(),
                            timeout=30, stream=True)
        if resp.status_code != 200:
            print(f"[飞书] 下载失败: {resp.status_code}")
            return False
        with open(dest, 'wb') as f:
            for chunk in resp.iter_content(8192):
                f.write(chunk)
        return True
