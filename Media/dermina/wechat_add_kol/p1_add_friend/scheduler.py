"""P1 添加好友 — 频率控制 + 队列管理"""
import json
import os
import random
import time
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
QUEUE_FILE = os.path.join(DATA_DIR, "add_queue.json")


def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def generate_queue(talents: list[dict], config: dict) -> str:
    """生成待添加队列文件，供人工审核"""
    ensure_data_dir()
    daily_limit = config.get("add_friend", {}).get("daily_limit", 20)
    greeting = config.get("add_friend", {}).get("greeting", "")

    batch = talents[:daily_limit]
    queue = {
        "generated_at": datetime.now().isoformat(),
        "greeting": greeting,
        "total": len(batch),
        "items": [
            {
                "index": i + 1,
                "name": t["name"],
                "contact": t["contact"],
                "phone": t["phone"],
                "source": t["source"],
                "record_id": t.get("record_id", ""),
                "status": "pending",
            }
            for i, t in enumerate(batch)
        ],
    }

    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)

    print(f"[scheduler] 生成队列: {len(batch)} 人 -> {QUEUE_FILE}")
    print(f"[scheduler] 请检查队列文件，确认后运行添加")
    return QUEUE_FILE


def load_queue() -> dict:
    if not os.path.exists(QUEUE_FILE):
        return {}
    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_queue(queue: dict):
    with open(QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, ensure_ascii=False, indent=2)


def execute_queue(config: dict) -> dict:
    """执行队列中的添加任务

    Returns:
        {"success": int, "failed": int, "skipped": int}
    """
    from core import wechat_core
    from core.feishu_client import update_bd_status

    queue = load_queue()
    if not queue:
        print("[scheduler] 队列为空，请先运行 pull")
        return {"success": 0, "failed": 0, "skipped": 0}

    items = queue.get("items", [])
    greeting = queue.get("greeting", "")
    interval_min = config.get("add_friend", {}).get("interval_min", 180)
    interval_max = config.get("add_friend", {}).get("interval_max", 300)

    stats = {"success": 0, "failed": 0, "skipped": 0}

    for item in items:
        if item["status"] != "pending":
            stats["skipped"] += 1
            continue

        target = item["contact"] or item["phone"]
        if not target:
            item["status"] = "no_contact"
            stats["skipped"] += 1
            continue

        print(f"[scheduler] 正在添加: {item['name']} ({target})")
        result = wechat_core.add_friend(target, greeting)

        if result["success"]:
            item["status"] = "sent"
            item["sent_at"] = datetime.now().isoformat()
            stats["success"] += 1
            if item.get("record_id") and item.get("source"):
                update_bd_status(item["source"], item["record_id"], "已添加")
        else:
            item["status"] = "failed"
            item["error"] = result["msg"]
            stats["failed"] += 1

        save_queue(queue)

        delay = random.randint(interval_min, interval_max)
        print(f"[scheduler] 等待 {delay} 秒...")
        time.sleep(delay)

    print(f"[scheduler] 完成: 成功={stats['success']}, 失败={stats['failed']}, 跳过={stats['skipped']}")
    return stats
