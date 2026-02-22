"""企业微信回调服务 - 接收外部联系人变更事件"""
import sys
import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from flask import Flask, request

# 加载加解密库
sys.path.insert(0, str(Path(__file__).parent))
from lib.WXBizMsgCrypt import WXBizMsgCrypt

# ========== 配置 ==========
CORP_ID = "wwee3df24b450051ae"
TOKEN = "BD2025AutoCallback"          # 自定义，配置时填一样的
ENCODING_AES_KEY = "B6d1txCMUBU7kB5TpQ7aEdVw773Y10uXLatok3T7Kb4"
AGENT_ID = "1000019"
SECRET = "FR3yf2zvO42ttm730TVhmR0CtwJYp_TsozeILDgX2jM"

# 任务队列文件
QUEUE_FILE = Path(__file__).parent / "pending_tasks.json"

app = Flask(__name__)


def _load_queue() -> list:
    if QUEUE_FILE.exists():
        return json.loads(QUEUE_FILE.read_text(encoding="utf-8"))
    return []


def _save_queue(tasks: list):
    QUEUE_FILE.write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def _add_task(task_type: str, data: dict):
    """添加任务到队列"""
    tasks = _load_queue()
    task = {
        "type": task_type,
        "data": data,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "status": "pending"
    }
    # 去重：同一 external_user_id 不重复添加
    ext_id = data.get("external_user_id", "")
    if any(t["data"].get("external_user_id") == ext_id
           and t["status"] == "pending" for t in tasks):
        print(f"[队列] 跳过重复任务: {ext_id}")
        return
    tasks.append(task)
    _save_queue(tasks)
    print(f"[队列] 新任务: {task_type} - {data}")


@app.route("/callback", methods=["GET", "POST"])
def callback():
    sig = request.args.get("msg_signature", "")
    ts = request.args.get("timestamp", "")
    nonce = request.args.get("nonce", "")

    wxcpt = WXBizMsgCrypt(TOKEN, ENCODING_AES_KEY, CORP_ID)

    if request.method == "GET":
        # 首次验证
        echostr = request.args.get("echostr", "")
        ret, reply = wxcpt.VerifyURL(sig, ts, nonce, echostr)
        if ret == 0:
            print(f"[回调] 验证成功")
            return reply
        print(f"[回调] 验证失败: ret={ret}")
        return "verify failed", 403

    # POST: 接收事件推送
    ret, xml_msg = wxcpt.DecryptMsg(request.data, sig, ts, nonce)
    if ret != 0:
        print(f"[回调] 解密失败: ret={ret}")
        return "decrypt failed", 403

    root = ET.fromstring(xml_msg)
    msg_type = root.find("MsgType")
    event = root.find("Event")

    if msg_type is not None and msg_type.text == "event":
        if event is not None and event.text == "change_external_contact":
            _handle_external_contact(root)

    return "success"


def _handle_external_contact(root):
    """处理外部联系人变更事件"""
    change_type = root.find("ChangeType").text
    user_id = root.find("UserID").text
    ext_id_node = root.find("ExternalUserID")
    ext_id = ext_id_node.text if ext_id_node is not None else ""

    print(f"[事件] {change_type}: user={user_id}, external={ext_id}")

    if change_type in ("add_external_contact", "add_half_external_contact"):
        # 好友通过 → 加入拉群队列
        welcome_node = root.find("WelcomeCode")
        _add_task("create_group", {
            "user_id": user_id,
            "external_user_id": ext_id,
            "welcome_code": welcome_node.text if welcome_node is not None else "",
            "change_type": change_type,
        })

    elif change_type == "del_follow_user":
        print(f"[事件] 客户 {ext_id} 删除了成员 {user_id}")


if __name__ == "__main__":
    print(f"[启动] CorpID={CORP_ID}, AgentID={AGENT_ID}")
    print(f"[启动] 队列文件: {QUEUE_FILE}")
    print(f"[启动] 监听 http://0.0.0.0:5000/callback")
    app.run(host="0.0.0.0", port=5000, debug=True)
