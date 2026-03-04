"""飞书多维表格读写客户端

供 step1（读手机号/写已申请）、step2（查待检测/写已通过）、step3（查待拉群/写已拉群）共用。
"""
import time
import logging
import requests
from datetime import datetime

logger = logging.getLogger("wecom_bot.feishu")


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
        logger.info("获取飞书 token...")
        resp = requests.post(
            f"{self.BASE}/auth/v3/tenant_access_token/internal",
            json={"app_id": self.app_id,
                  "app_secret": self.app_secret},
            timeout=10)
        data = resp.json()
        self._token = data.get("tenant_access_token", "")
        self._token_expires = now + data.get("expire", 7200)
        if self._token:
            logger.info("飞书 token 获取成功")
        else:
            logger.error(f"飞书 token 获取失败: {data}")
        return self._token

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._get_token()}"}

    def get_pending_phones(self, app_token: str, table_id: str,
                           limit: int = 100) -> list[dict]:
        """读取手机号非空 & 已申请为空 & 操作微信为空的记录。

        使用 GET /records 逐页读取 + 客户端过滤。
        返回 [{"record_id": ..., "phone": ..., "name": ...}, ...]
        """
        url = (f"{self.BASE}/bitable/v1/apps/{app_token}"
               f"/tables/{table_id}/records")
        results = []
        page_token = None
        logger.debug(f"读取记录: app={app_token} table={table_id}")

        while True:
            params = {"page_size": 100}
            if page_token:
                params["page_token"] = page_token
            try:
                resp = requests.get(url, headers=self._headers(),
                                    params=params, timeout=15)
                data = resp.json()
            except requests.exceptions.RequestException as e:
                logger.error(f"飞书 API 请求失败: {e}")
                break
            code = data.get("code")
            items_count = len(data.get("data", {}).get("items", []))
            logger.info(f"飞书响应 code={code} items={items_count}")
            if code != 0:
                logger.error(f"飞书读取失败: code={code} msg={data.get('msg','')}")
                break

            for item in data.get("data", {}).get("items", []):
                fields = item.get("fields", {})
                phone = self._text_val(fields.get("手机号", ""))
                applied = self._text_val(
                    fields.get("已申请", ""))
                wecom = self._text_val(
                    fields.get("操作微信", ""))
                if phone and not applied and not wecom:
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
        logger.debug(f"更新字段: record={record_id} "
                     f"{field_name}={value}")
        resp = requests.put(
            url, headers=self._headers(),
            json={"fields": {field_name: value}},
            timeout=10)
        data = resp.json()
        if data.get("code") != 0:
            logger.error(f"飞书更新失败: {data}")
            return False
        logger.debug(f"更新成功: {record_id} {field_name}")
        return True

    def mark_applied(self, record: dict) -> bool:
        """在已申请字段写入当前时间（秒级，供 Step2 排序匹配）"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return self.update_field(
            record["app_token"], record["table_id"],
            record["record_id"], "已申请", now)

    def mark_grouped(self, app_token: str, table_id: str,
                     record_id: str) -> bool:
        """在已拉群字段写入当前时间"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        return self.update_field(
            app_token, table_id, record_id,
            "已拉群", now)

    def mark_passed(self, app_token: str, table_id: str,
                    record_id: str) -> bool:
        """在已通过字段写入当前时间"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        return self.update_field(
            app_token, table_id, record_id,
            "已通过", now)

    def write_external_userid(self, app_token: str,
                              table_id: str, record_id: str,
                              eid: str) -> bool:
        """写入 external_userid 字段"""
        return self.update_field(
            app_token, table_id, record_id,
            "external_userid", eid)

    def write_wecom_userid(self, app_token: str,
                           table_id: str, record_id: str,
                           userid: str) -> bool:
        """写入操作微信字段"""
        return self.update_field(
            app_token, table_id, record_id,
            "操作微信", userid)

    def _get_all_records(self, app_token: str,
                         table_id: str) -> list[dict]:
        """读取表格全部记录（分页）"""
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
                logger.error(f"飞书读取失败: {data}")
                break
            for item in data.get("data", {}).get("items", []):
                item["_app_token"] = app_token
                item["_table_id"] = table_id
                results.append(item)
            if not data.get("data", {}).get("has_more"):
                break
            page_token = data["data"].get("page_token")
        return results

    def get_known_eids(self, app_token: str,
                        table_id: str,
                        wecom_userid: str = "") -> set[str]:
        """获取飞书中已有 external_userid 的记录（已处理过的好友）"""
        records = self._get_all_records(app_token, table_id)
        eids = set()
        for item in records:
            fields = item.get("fields", {})
            eid = self._text_val(fields.get("external_userid", ""))
            wecom = self._text_val(fields.get("操作微信", ""))
            if eid and (not wecom_userid or wecom == wecom_userid):
                eids.add(eid)
        return eids

    # ========== 基线表操作 ==========

    def get_baseline_eids(self, app_token: str,
                          table_id: str,
                          userid: str = "") -> set[str]:
        """读取基线表中指定 userid 列的所有 eid"""
        if not table_id:
            return set()
        records = self._get_all_records(app_token, table_id)
        eids = set()
        field_name = userid or "external_userid"
        for item in records:
            fields = item.get("fields", {})
            eid = self._text_val(fields.get(field_name, ""))
            if eid:
                eids.add(eid)
        logger.debug(f"基线表 {field_name}: {len(eids)} 条")
        return eids

    def add_baseline_eids(self, app_token: str,
                          table_id: str,
                          eids: list[str],
                          userid: str = "") -> int:
        """批量添加 eid 到基线表，返回成功数"""
        if not table_id or not eids:
            return 0
        field_name = userid or "external_userid"
        url = (f"{self.BASE}/bitable/v1/apps/{app_token}"
               f"/tables/{table_id}/records/batch_create")
        added = 0
        for i in range(0, len(eids), 500):
            batch = eids[i:i+500]
            records = [{"fields": {field_name: eid}}
                       for eid in batch]
            resp = requests.post(
                url, headers=self._headers(),
                json={"records": records}, timeout=30)
            data = resp.json()
            if data.get("code") == 0:
                added += len(batch)
            else:
                logger.error(f"基线表写入失败: {data}")
        logger.info(f"基线表新增 {added} 条")
        return added

    def init_baseline(self, app_token: str,
                      table_id: str,
                      all_eids: list[str],
                      userid: str = "") -> int:
        """初始化基线表（只添加新的 eid）"""
        if not table_id:
            logger.error("基线表 table_id 未配置")
            return 0
        existing = self.get_baseline_eids(
            app_token, table_id, userid)
        new_eids = [e for e in all_eids if e not in existing]
        if not new_eids:
            logger.info("基线表已是最新")
            return 0
        return self.add_baseline_eids(
            app_token, table_id, new_eids, userid)

    def get_pending_check(self, app_token: str,
                          table_id: str,
                          wecom_userid: str = "") -> list[dict]:
        """已申请非空 & 已通过为空 & 已拉群为空 & 操作微信==userid → Step2 待检测"""
        records = self._get_all_records(app_token, table_id)
        results = []
        for item in records:
            fields = item.get("fields", {})
            applied = self._text_val(fields.get("已申请", ""))
            passed = self._text_val(fields.get("已通过", ""))
            grouped = self._text_val(fields.get("已拉群", ""))
            wecom = self._text_val(fields.get("操作微信", ""))
            if not applied or passed or grouped:
                continue
            if wecom_userid and wecom != wecom_userid:
                continue
            name = self._text_val(
                fields.get("达人名称", ""))
            search_name = self._text_val(
                fields.get("搜索昵称", ""))
            results.append({
                "record_id": item["record_id"],
                "name": name,
                "search_name": search_name,
                "applied_time": applied,
                "app_token": app_token,
                "table_id": table_id,
            })
        # 按已申请时间排序（早的在前）
        results.sort(key=lambda r: r.get("applied_time", ""))
        logger.debug(f"待检测记录({wecom_userid or '全部'}): "
                     f"{len(results)} 条")
        return results

    def get_pending_group(self, app_token: str,
                          table_id: str,
                          wecom_userid: str = "") -> list[dict]:
        """已通过非空 & 已拉群为空 & 操作微信==userid → Step3 待拉群"""
        records = self._get_all_records(app_token, table_id)
        results = []
        for item in records:
            fields = item.get("fields", {})
            passed = self._text_val(fields.get("已通过", ""))
            grouped = self._text_val(fields.get("已拉群", ""))
            wecom = self._text_val(fields.get("操作微信", ""))
            if not passed or grouped:
                continue
            if wecom_userid and wecom != wecom_userid:
                continue
            name = self._text_val(
                fields.get("达人名称", ""))
            eid = self._text_val(
                fields.get("external_userid", ""))
            wecom_name = self._text_val(
                fields.get("微信昵称", ""))
            results.append({
                "record_id": item["record_id"],
                "name": name,
                "wecom_name": wecom_name,
                "external_userid": eid,
                "app_token": app_token,
                "table_id": table_id,
            })
        logger.debug(f"待拉群记录({wecom_userid or '全部'}): "
                     f"{len(results)} 条")
        return results

    def fetch_message_records(self, app_token: str,
                              table_id: str) -> list[dict]:
        """读取话术表全部记录（原始 items）"""
        url = (f"{self.BASE}/bitable/v1/apps/{app_token}"
               f"/tables/{table_id}/records")
        logger.debug(f"读取话术表: app={app_token}")
        resp = requests.get(url, headers=self._headers(),
                            params={"page_size": 100},
                            timeout=15)
        data = resp.json()
        if data.get("code") != 0:
            logger.error(f"话术读取失败: {data}")
            return []
        items = data.get("data", {}).get("items", [])
        logger.debug(f"话术记录数: {len(items)}")
        return items

    def download_file(self, file_token: str,
                      dest: str) -> bool:
        """下载飞书附件到本地"""
        url = (f"{self.BASE}/drive/v1/medias"
               f"/{file_token}/download")
        logger.debug(f"下载附件: {file_token} -> {dest}")
        resp = requests.get(url, headers=self._headers(),
                            timeout=30, stream=True)
        if resp.status_code != 200:
            logger.error(f"下载失败: status={resp.status_code}"
                         f" body={resp.text[:200]}")
            return False
        with open(dest, 'wb') as f:
            for chunk in resp.iter_content(8192):
                f.write(chunk)
        logger.debug(f"下载完成: {dest}")
        return True
