"""飞书多维表格写入"""
import time
import requests
from .config import (
    FEISHU_APP_ID,
    FEISHU_APP_SECRET,
    FEISHU_APP_TOKEN,
    FEISHU_TABLE_ID,
    BATCH_SIZE,
)

_token_cache = {"token": "", "expires_at": 0}


def _get_tenant_token() -> str:
    """获取飞书 tenant_access_token，带缓存"""
    now = time.time()
    if _token_cache["token"] and now < _token_cache["expires_at"]:
        return _token_cache["token"]

    resp = requests.post(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        json={"app_id": FEISHU_APP_ID, "app_secret": FEISHU_APP_SECRET},
        timeout=10,
    )
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"飞书 token 获取失败: {data}")

    token = data["tenant_access_token"]
    _token_cache["token"] = token
    _token_cache["expires_at"] = now + data.get("expire", 7200) - 60
    print(f"[feishu] token 获取成功，有效期 {data.get('expire', 7200)}s")
    return token


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {_get_tenant_token()}",
        "Content-Type": "application/json",
    }


# 字段映射：代码 key → 飞书字段名
FIELD_MAP = {
    "name": "达人名称",
    "contact": "微信号",
    "phone": "手机号",
    "sales": "带货销售额",
    "fans": "粉丝数",
    "category": "类目",
    "collect_time": "采集时间",
    "source": "来源",
}


def _build_record(talent: dict) -> dict:
    """将达人信息转为飞书多维表格记录格式"""
    fields = {}
    for key, field_name in FIELD_MAP.items():
        value = talent.get(key, "")
        if value:
            fields[field_name] = value
    return {"fields": fields}


def write_talents(talents: list[dict]) -> int:
    """分批写入达人信息到飞书多维表格，返回成功写入条数"""
    if not talents:
        print("[feishu] 无数据需要写入")
        return 0

    base_url = (
        f"https://open.feishu.cn/open-apis/bitable/v1"
        f"/apps/{FEISHU_APP_TOKEN}/tables/{FEISHU_TABLE_ID}/records/batch_create"
    )

    total_written = 0
    for i in range(0, len(talents), BATCH_SIZE):
        batch = talents[i : i + BATCH_SIZE]
        records = [_build_record(t) for t in batch]

        resp = requests.post(
            base_url,
            json={"records": records},
            headers=_headers(),
            timeout=30,
        )
        data = resp.json()
        if data.get("code") == 0:
            count = len(data.get("data", {}).get("records", []))
            total_written += count
            print(f"[feishu] 批次 {i // BATCH_SIZE + 1}: 写入 {count} 条")
        else:
            print(f"[feishu] 批次 {i // BATCH_SIZE + 1} 写入失败: {data}")

    print(f"[feishu] 共写入 {total_written}/{len(talents)} 条")
    return total_written
