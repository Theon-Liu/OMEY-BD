"""Step2: 轮询企业微信 API 检测新增好友

每 N 分钟调用 externalcontact/list 获取好友列表，
对比历史记录，新增好友写入 pending_tasks.json 供 Step3 拉群。
"""
import json
import time
import requests
from pathlib import Path

BASE_URL = "https://qyapi.weixin.qq.com/cgi-bin"
_HERE = Path(__file__).parent


class PollService:
    """好友轮询服务，支持外部传入 config dict"""

    def __init__(self, config: dict, data_dir: Path = None):
        wecom = config.get('wecom', {})
        self.corp_id = wecom.get('corp_id', '')
        self.secret = wecom.get('secret', '')

        poll_cfg = config.get('poll', {})
        self.watch_userids = poll_cfg.get(
            'watch_userids', ['LiGang'])
        self.interval = poll_cfg.get('interval', 300)

        # 数据文件路径
        data_cfg = config.get('data', {})
        base = data_dir or _HERE
        self.queue_file = base / data_cfg.get(
            'pending_tasks', 'pending_tasks.json')
        self.known_file = base / data_cfg.get(
            'known_contacts', 'known_contacts.json')

        self._token_cache = {"token": "", "expires_at": 0}
        self._running = False

    def _get_token(self) -> str:
        now = time.time()
        c = self._token_cache
        if c["token"] and now < c["expires_at"] - 60:
            return c["token"]
        resp = requests.get(
            f"{BASE_URL}/gettoken",
            params={"corpid": self.corp_id,
                    "corpsecret": self.secret},
            timeout=10)
        data = resp.json()
        if data.get("errcode") != 0:
            print(f"[错误] 获取 token 失败: {data}")
            return ""
        c["token"] = data["access_token"]
        c["expires_at"] = now + data.get(
            "expires_in", 7200)
        print(f"[Token] 获取成功")
        return c["token"]

    def _get_contacts(self, userid: str) -> list[str]:
        token = self._get_token()
        if not token:
            return []
        resp = requests.get(
            f"{BASE_URL}/externalcontact/list",
            params={"access_token": token,
                    "userid": userid},
            timeout=10)
        data = resp.json()
        if data.get("errcode") != 0:
            print(f"[错误] 获取好友列表失败: {data}")
            return []
        contacts = data.get("external_userid", [])
        print(f"[轮询] {userid} 当前好友数: "
              f"{len(contacts)}")
        return contacts

    def _get_detail(self, eid: str) -> dict:
        token = self._get_token()
        if not token:
            return {}
        resp = requests.get(
            f"{BASE_URL}/externalcontact/get",
            params={"access_token": token,
                    "external_userid": eid},
            timeout=10)
        data = resp.json()
        if data.get("errcode") != 0:
            return {}
        info = data.get("external_contact", {})
        return {
            "external_userid": eid,
            "name": info.get("name", ""),
            "type": info.get("type", 0),
        }

    # ========== 文件 IO ==========

    def _load_known(self) -> dict:
        if self.known_file.exists():
            return json.loads(
                self.known_file.read_text(encoding="utf-8"))
        return {}

    def _save_known(self, known: dict):
        self.known_file.write_text(
            json.dumps(known, ensure_ascii=False, indent=2),
            encoding="utf-8")

    def _load_queue(self) -> list:
        if self.queue_file.exists():
            return json.loads(
                self.queue_file.read_text(encoding="utf-8"))
        return []

    def _save_queue(self, tasks: list):
        self.queue_file.write_text(
            json.dumps(tasks, ensure_ascii=False, indent=2),
            encoding="utf-8")

    def _add_task(self, uid: str, eid: str, name: str):
        tasks = self._load_queue()
        if any(t["data"].get("external_userid") == eid
               and t["status"] == "pending"
               for t in tasks):
            print(f"[队列] 跳过重复: {name}")
            return
        tasks.append({
            "type": "new_friend",
            "data": {"user_id": uid,
                     "external_userid": eid,
                     "name": name},
            "created_at": time.strftime(
                "%Y-%m-%d %H:%M:%S"),
            "status": "pending",
        })
        self._save_queue(tasks)
        print(f"[队列] 新好友入队: {name} ({eid})")

    # ========== 轮询 ==========

    def poll_once(self) -> list[str]:
        """执行一次轮询，返回新增好友 eid 列表"""
        known = self._load_known()
        new_friends = []
        for uid in self.watch_userids:
            current = self._get_contacts(uid)
            if not current:
                continue
            prev = set(known.get(uid, []))
            added = [e for e in current if e not in prev]
            if added:
                print(f"[发现] {uid} 新增 "
                      f"{len(added)} 个好友")
                for eid in added:
                    detail = self._get_detail(eid)
                    name = detail.get("name", eid)
                    self._add_task(uid, eid, name)
                    new_friends.append(eid)
            known[uid] = current
        self._save_known(known)
        return new_friends

    def run_loop(self):
        """启动轮询循环"""
        print(f"[启动] Step2 好友轮询")
        print(f"[配置] 监听: {self.watch_userids}, "
              f"间隔: {self.interval}s")

        known = self._load_known()
        if not known:
            print("[初始化] 首次运行，记录当前好友...")
            for uid in self.watch_userids:
                known[uid] = self._get_contacts(uid)
            self._save_known(known)
            n = sum(len(v) for v in known.values())
            print(f"[初始化] 已记录 {n} 个联系人")

        self._running = True
        while self._running:
            try:
                new = self.poll_once()
                if new:
                    print(f"[结果] 新增 {len(new)} 个")
                else:
                    print("[结果] 无新增好友")
            except Exception as e:
                print(f"[异常] 轮询出错: {e}")
            # 可中断的等待
            for _ in range(self.interval):
                if not self._running:
                    break
                time.sleep(1)

    def stop(self):
        self._running = False


# ========== 独立运行 ==========

def run():
    import yaml
    cfg_path = _HERE.parent / 'config.yaml'
    if not cfg_path.exists():
        cfg_path = _HERE / 'config.yaml'
    with open(cfg_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    svc = PollService(config, data_dir=_HERE.parent)
    svc.run_loop()


if __name__ == "__main__":
    run()
