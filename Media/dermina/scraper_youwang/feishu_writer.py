"""飞书多维表格写入 — 友望数据达人"""
import time
from datetime import datetime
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
    "video_id": "视频号",
    "rank": "排名",
    "desc": "描述",
    "live_count": "直播场次",
    "est_sales_amount": "预估销售额",
    "est_sales_volume": "预估销量",
    "avg_sales": "场均销售额",
    "avg_viewers": "场均观看人次",
    "total_viewers": "观众总数",
    "fans": "粉丝数",
    "bio": "达人简介",
    "collect_time": "采集时间",
    "source": "来源平台",
    "bd_status": "BD状态",
}


def _to_number(val: str) -> int | float | str:
    """尝试将字符串转为数字，失败则返回原字符串"""
    if not val:
        return ""
    # 去掉前导零的纯数字
    cleaned = val.strip().lstrip("0") or "0"
    try:
        return int(cleaned)
    except ValueError:
        try:
            return float(cleaned)
        except ValueError:
            return val


def _to_timestamp_ms(val: str) -> int | str:
    """将 'YYYY-MM-DD HH:MM' 转为毫秒时间戳"""
    if not val:
        return ""
    try:
        dt = datetime.strptime(val, "%Y-%m-%d %H:%M")
        return int(dt.timestamp() * 1000)
    except ValueError:
        return val


# 数字类型字段（飞书 type=2）— 用户已改为文本，暂不转换
_NUMBER_FIELDS = set()
# 日期类型字段（飞书 type=5）
_DATE_FIELDS = {"采集时间"}


def _build_record(talent: dict) -> dict:
    """将达人信息转为飞书多维表格记录格式"""
    fields = {}
    for key, field_name in FIELD_MAP.items():
        value = talent.get(key, "")
        if value:
            if field_name in _NUMBER_FIELDS:
                value = _to_number(value)
            elif field_name in _DATE_FIELDS:
                value = _to_timestamp_ms(value)
            fields[field_name] = value
    return {"fields": fields}


def get_existing_names() -> set[str]:
    """读取飞书表格中已有的达人名称集合"""
    base_url = (
        f"https://open.feishu.cn/open-apis/bitable/v1"
        f"/apps/{FEISHU_APP_TOKEN}/tables/{FEISHU_TABLE_ID}/records"
    )
    names = set()
    page_token = None
    while True:
        params = {"page_size": 500, "field_names": '["达人名称"]'}
        if page_token:
            params["page_token"] = page_token
        resp = requests.get(base_url, params=params,
                            headers=_headers(), timeout=15)
        data = resp.json()
        if data.get("code") != 0:
            print(f"[feishu] 读取已有记录失败: {data}")
            break
        items = data.get("data", {}).get("items", [])
        for item in items:
            name = item.get("fields", {}).get("达人名称", "")
            if name:
                names.add(name)
        if not data.get("data", {}).get("has_more"):
            break
        page_token = data["data"].get("page_token")
    print(f"[feishu] 已有 {len(names)} 个达人")
    return names


def write_talents(talents: list[dict]) -> int:
    """分批写入达人信息到飞书多维表格，返回成功写入条数"""
    if not talents:
        print("[feishu] 无数据需要写入")
        return 0

    base_url = (
        f"https://open.feishu.cn/open-apis/bitable/v1"
        f"/apps/{FEISHU_APP_TOKEN}/tables/{FEISHU_TABLE_ID}"
        f"/records/batch_create"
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
            print(f"[feishu] 批次 {i // BATCH_SIZE + 1}: "
                  f"写入 {count} 条")
        else:
            print(f"[feishu] 批次 {i // BATCH_SIZE + 1} "
                  f"写入失败: {data}")

    print(f"[feishu] 共写入 {total_written}/{len(talents)} 条")
    return total_written
