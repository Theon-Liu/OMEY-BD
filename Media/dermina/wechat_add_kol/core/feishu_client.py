"""飞书多维表格客户端 — 读取 + 回写"""
import time
import requests
import yaml
import os
from typing import Optional

_token_cache = {"token": "", "expires_at": 0}


def _get_config_path():
    """获取 config.yaml 路径（向上两级找）"""
    base = os.path.dirname(os.path.dirname(__file__))
    return os.path.join(base, "config.yaml")


def load_config():
    """加载 config.yaml"""
    with open(_get_config_path(), "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _get_tenant_token(cfg) -> str:
    """获取飞书 tenant_access_token，带缓存"""
    now = time.time()
    if _token_cache["token"] and now < _token_cache["expires_at"]:
        return _token_cache["token"]

    resp = requests.post(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        json={
            "app_id": cfg["feishu"]["app_id"],
            "app_secret": cfg["feishu"]["app_secret"],
        },
        timeout=10,
    )
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"飞书 token 获取失败: {data}")

    token = data["tenant_access_token"]
    _token_cache["token"] = token
    _token_cache["expires_at"] = now + data.get("expire", 7200) - 60
    print(f"[feishu] token 获取成功")
    return token


def _headers(cfg) -> dict:
    return {
        "Authorization": f"Bearer {_get_tenant_token(cfg)}",
        "Content-Type": "application/json",
    }


# ── 读取达人 ──

def read_talents(source: str = "both") -> list[dict]:
    """读取待添加的达人列表

    Args:
        source: wxstore / youwang / both

    Returns:
        [{"record_id", "name", "contact", "phone", "source"}]
    """
    cfg = load_config()
    filter_cfg = cfg.get("filter", {})
    bd_status_empty = filter_cfg.get("bd_status_empty", True)

    tables = []
    if source in ("wxstore", "both"):
        tables.append(("wxstore", cfg["feishu"]["wxstore"]))
    if source in ("youwang", "both"):
        tables.append(("youwang", cfg["feishu"]["youwang"]))

    all_talents = []
    for src_name, table_cfg in tables:
        talents = _read_from_table(cfg, table_cfg, src_name, bd_status_empty)
        all_talents.extend(talents)

    print(f"[feishu] 共读取 {len(all_talents)} 个待添加达人")
    return all_talents


def _read_from_table(cfg, table_cfg, src_name, bd_status_empty) -> list[dict]:
    """从单个表读取达人"""
    base_url = (
        f"https://open.feishu.cn/open-apis/bitable/v1"
        f"/apps/{table_cfg['app_token']}/tables/{table_cfg['table_id']}/records"
    )
    talents = []
    page_token = None

    while True:
        params = {"page_size": 500}
        if page_token:
            params["page_token"] = page_token

        resp = requests.get(base_url, params=params,
                            headers=_headers(cfg), timeout=15)
        data = resp.json()
        if data.get("code") != 0:
            print(f"[feishu] 读取 {src_name} 失败: {data}")
            break

        for item in data.get("data", {}).get("items", []):
            fields = item.get("fields", {})
            if bd_status_empty and fields.get("BD状态"):
                continue
            contact = fields.get("微信号", "")
            phone = fields.get("手机号", "")
            if not contact and not phone:
                continue
            talents.append({
                "record_id": item.get("record_id"),
                "name": fields.get("达人名称", ""),
                "contact": contact,
                "phone": phone,
                "source": src_name,
            })

        if not data.get("data", {}).get("has_more"):
            break
        page_token = data["data"].get("page_token")

    print(f"[feishu] {src_name}: {len(talents)} 个待添加")
    return talents


# ── 回写状态 ──

def update_bd_status(source: str, record_id: str, status: str) -> bool:
    """更新达人 BD 状态

    Args:
        source: wxstore / youwang
        record_id: 飞书记录 ID
        status: 新状态值（如 "已添加"、"已建群"）
    """
    cfg = load_config()
    table_cfg = cfg["feishu"].get(source)
    if not table_cfg:
        print(f"[feishu] 未知来源: {source}")
        return False

    url = (
        f"https://open.feishu.cn/open-apis/bitable/v1"
        f"/apps/{table_cfg['app_token']}/tables/{table_cfg['table_id']}"
        f"/records/{record_id}"
    )
    resp = requests.put(
        url,
        json={"fields": {"BD状态": status}},
        headers=_headers(cfg),
        timeout=10,
    )
    data = resp.json()
    if data.get("code") == 0:
        print(f"[feishu] 更新 {record_id}: BD状态={status}")
        return True
    else:
        print(f"[feishu] 更新失败: {data}")
        return False
