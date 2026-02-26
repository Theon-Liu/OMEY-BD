"""Step2: 轮询企业微信 API 检测好友通过

从飞书读取"已申请非空 & 已拉群为空"的记录，
调用企微 API 获取好友列表，按名称匹配，
匹配成功则写"已通过"时间 + external_userid。
"""
import time
import logging
import requests
from pathlib import Path

logger = logging.getLogger("wecom_bot.poll")

BASE_URL = "https://qyapi.weixin.qq.com/cgi-bin"
_HERE = Path(__file__).parent


class IPNotWhitelistedError(Exception):
    """企微 API 返回 60020：IP 不在白名单"""
    def __init__(self, ip: str, errmsg: str = ""):
        self.ip = ip
        self.errmsg = errmsg
        super().__init__(
            f"当前公网 IP ({ip}) 不在企微白名单中")


def get_public_ip() -> str:
    """查询本机公网 IP"""
    for url in [
        "https://httpbin.org/ip",
        "https://api.ipify.org?format=json",
    ]:
        try:
            resp = requests.get(url, timeout=5)
            data = resp.json()
            return data.get("origin") or data.get("ip") or "未知"
        except Exception:
            continue
    return "查询失败"


class PollService:
    """好友轮询服务，飞书字段驱动"""

    def __init__(self, config: dict, feishu=None):
        wecom = config.get('wecom', {})
        self.corp_id = wecom.get('corp_id', '')
        self.secret = wecom.get('secret', '')

        poll_cfg = config.get('poll', {})
        self.watch_userids = poll_cfg.get(
            'watch_userids', ['LiGang'])
        self.interval = poll_cfg.get('interval', 300)

        self.feishu = feishu
        self.sources = config.get(
            'add_friend', {}).get('sources', [])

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
            if data.get("errcode") == 60020:
                ip = get_public_ip()
                logger.error(f"IP 不在白名单: {ip}")
                raise IPNotWhitelistedError(ip, data.get("errmsg", ""))
            logger.error(f"获取 token 失败: {data}")
            return ""
        c["token"] = data["access_token"]
        c["expires_at"] = now + data.get(
            "expires_in", 7200)
        logger.debug("企微 token 获取成功")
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
            logger.error(f"获取好友列表失败: {data}")
            return []
        contacts = data.get("external_userid", [])
        logger.debug(
            f"{userid} 当前好友数: {len(contacts)}")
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
            logger.error(
                f"获取联系人详情失败: {eid} {data}")
            return {}
        info = data.get("external_contact", {})
        return {
            "external_userid": eid,
            "name": info.get("name", ""),
            "type": info.get("type", 0),
        }

    def _get_contact_names(self, userid: str) -> dict[str, str]:
        """获取单个 userid 的好友 {name: eid} 映射"""
        name_map = {}
        eids = self._get_contacts(userid)
        for eid in eids:
            detail = self._get_detail(eid)
            name = detail.get("name", "")
            if name:
                name_map[name] = eid
        logger.debug(f"{userid} 好友映射: {len(name_map)} 人")
        return name_map

    def poll_once(self) -> list[dict]:
        """执行一次轮询，按 userid 分别检测，返回新通过的记录列表"""
        if not self.feishu:
            logger.error("未注入 feishu 客户端")
            return []

        all_passed = []
        for userid in self.watch_userids:
            # 1. 从飞书读取该 userid 的待检测记录
            pending = []
            for src in self.sources:
                recs = self.feishu.get_pending_check(
                    src['app_token'], src['table_id'],
                    wecom_userid=userid)
                pending.extend(recs)
            if not pending:
                logger.debug(f"{userid}: 无待检测记录")
                continue
            logger.info(f"{userid}: 待检测 {len(pending)} 条")

            # 2. 获取该 userid 的企微好友映射
            name_map = self._get_contact_names(userid)
            if not name_map:
                logger.debug(f"{userid}: 好友列表为空")
                continue

            # 3. 名称匹配
            for rec in pending:
                name = rec.get("name", "")
                eid = name_map.get(name)
                if not eid:
                    continue
                logger.info(
                    f"好友已通过: {name} ({eid}) [{userid}]")
                self.feishu.mark_passed(
                    rec['app_token'], rec['table_id'],
                    rec['record_id'])
                self.feishu.write_external_userid(
                    rec['app_token'], rec['table_id'],
                    rec['record_id'], eid)
                self.feishu.update_field(
                    rec['app_token'], rec['table_id'],
                    rec['record_id'], "微信昵称", name)
                rec['external_userid'] = eid
                all_passed.append(rec)
        return all_passed

    def run_loop(self):
        """启动轮询循环"""
        logger.info("Step2 好友轮询启动")
        logger.info(f"监听: {self.watch_userids}, "
              f"间隔: {self.interval}s")
        self._running = True
        while self._running:
            try:
                new = self.poll_once()
                if new:
                    logger.info(
                        f"轮询新增通过 {len(new)} 个")
                else:
                    logger.debug("轮询无新增通过")
            except Exception as e:
                logger.error(
                    f"轮询出错: {e}", exc_info=True)
            for _ in range(self.interval):
                if not self._running:
                    break
                time.sleep(1)

    def stop(self):
        self._running = False


# ========== 独立运行 ==========

def run():
    import yaml
    from feishu_client import FeishuClient
    cfg_path = _HERE.parent / 'config.yaml'
    if not cfg_path.exists():
        cfg_path = _HERE / 'config.yaml'
    with open(cfg_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    fcfg = config.get('feishu', {})
    feishu = FeishuClient(
        fcfg.get('app_id', ''),
        fcfg.get('app_secret', ''))
    svc = PollService(config, feishu=feishu)
    svc.run_loop()


if __name__ == "__main__":
    run()
