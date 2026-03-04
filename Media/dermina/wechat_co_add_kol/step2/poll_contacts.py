"""Step2: 轮询企业微信 API 检测好友通过

飞书基线表方案：
- 基线表 = Step1 之前的所有老好友 eid（需手动初始化）
- 新增好友 = 当前好友 - 基线表 - 达人表已处理
- 新增好友按申请时间顺序分配给待检测记录
- 完全不依赖名称匹配
"""
import time
import logging
import requests
import difflib
import re
from pathlib import Path
from datetime import datetime

logger = logging.getLogger("wecom_bot.poll")

BASE_URL = "https://qyapi.weixin.qq.com/cgi-bin"
_HERE = Path(__file__).parent


def fuzzy_match_name(name1: str, name2: str, threshold: float = 0.75) -> bool:
    """模糊匹配昵称

    Args:
        name1: 第一个昵称
        name2: 第二个昵称
        threshold: 相似度阈值（0-1）

    Returns:
        是否匹配
    """
    if not name1 or not name2:
        return False

    # 1. 完全匹配
    if name1 == name2:
        return True

    # 2. 去除空格、标点后匹配
    clean1 = re.sub(r'[^\w]', '', name1)
    clean2 = re.sub(r'[^\w]', '', name2)
    if clean1 == clean2:
        return True

    # 3. 包含关系（搜索昵称可能包含额外信息）
    if name1 in name2 or name2 in name1:
        return True

    # 4. 编辑距离相似度
    similarity = difflib.SequenceMatcher(None, name1, name2).ratio()
    return similarity >= threshold


def parse_applied_time(time_str: str) -> int:
    """将飞书的时间字符串转为 Unix 时间戳

    Args:
        time_str: 时间字符串，格式 "YYYY-MM-DD HH:MM:SS"

    Returns:
        Unix 时间戳（秒），解析失败返回 0
    """
    try:
        dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M:%S")
        return int(dt.timestamp())
    except:
        return 0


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
        # API 代理（硬编码，确保所有客户端都走代理）
        self.proxy_url = 'http://106.14.38.162:9801/proxy/wecom'

        poll_cfg = config.get('poll', {})
        self.watch_userids = poll_cfg.get(
            'watch_userids', ['LiGang'])
        self.interval = poll_cfg.get('interval', 300)
        # 基线表配置
        self.baseline_app_token = poll_cfg.get(
            'baseline_app_token', '')
        self.baseline_table_id = poll_cfg.get(
            'baseline_table_id', '')

        self.feishu = feishu
        self.sources = config.get(
            'add_friend', {}).get('sources', [])

        # 匹配配置
        match_cfg = poll_cfg.get('match', {})
        self.time_window = match_cfg.get('time_window', 86400)  # 默认1天
        self.similarity_threshold = match_cfg.get('similarity_threshold', 0.75)

        logger.info(f"匹配配置: 时间窗口={self.time_window}秒, 相似度阈值={self.similarity_threshold}")

        self._token_cache = {"token": "", "expires_at": 0}
        self._running = False

    def _request_via_proxy(self, url: str, params: dict) -> dict:
        """通过代理服务器发送企微 API 请求"""
        try:
            resp = requests.post(
                self.proxy_url,
                json={"url": url, "params": params},
                timeout=20)
            return resp.json()
        except Exception as e:
            logger.error(f"代理请求失败: {e}")
            return {"errcode": -1, "errmsg": str(e)}

    def _get_token(self) -> str:
        now = time.time()
        c = self._token_cache
        if c["token"] and now < c["expires_at"] - 60:
            return c["token"]
        url = f"{BASE_URL}/gettoken"
        params = {"corpid": self.corp_id,
                  "corpsecret": self.secret}
        if self.proxy_url:
            data = self._request_via_proxy(url, params)
        else:
            resp = requests.get(url, params=params, timeout=10)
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
        url = f"{BASE_URL}/externalcontact/list"
        params = {"access_token": token, "userid": userid}
        if self.proxy_url:
            data = self._request_via_proxy(url, params)
        else:
            resp = requests.get(url, params=params, timeout=10)
            data = resp.json()
        if data.get("errcode") != 0:
            logger.error(f"获取好友列表失败: {data}")
            return []
        contacts = data.get("external_userid", [])
        logger.debug(
            f"{userid} 当前好友数: {len(contacts)}")
        return contacts

    def _get_detail(self, eid: str,
                    userid: str = "") -> dict:
        token = self._get_token()
        if not token:
            return {}
        url = f"{BASE_URL}/externalcontact/get"
        params = {"access_token": token,
                  "external_userid": eid}
        if self.proxy_url:
            data = self._request_via_proxy(url, params)
        else:
            resp = requests.get(url, params=params, timeout=10)
            data = resp.json()
        if data.get("errcode") != 0:
            logger.error(
                f"获取联系人详情失败: {eid} {data}")
            return {}
        info = data.get("external_contact", {})
        # 从 follow_user 中提取 add_time
        add_time = 0
        for fu in data.get("follow_user", []):
            if not userid or fu.get("userid") == userid:
                add_time = fu.get("add_time", 0)
                break
        return {
            "external_userid": eid,
            "name": info.get("name", ""),
            "type": info.get("type", 0),
            "add_time": add_time,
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

    def init_baseline(self) -> int:
        """初始化基线表（把当前所有好友写入）"""
        if not self.baseline_table_id:
            logger.error("基线表未配置")
            return 0
        all_eids = []
        for userid in self.watch_userids:
            eids = self._get_contacts(userid)
            all_eids.extend(eids)
        if not all_eids:
            logger.warning("当前无好友，基线表为空")
            return 0
        return self.feishu.init_baseline(
            self.baseline_app_token,
            self.baseline_table_id,
            all_eids)

    def poll_once(self) -> list[dict]:
        """基于飞书基线表的增量检测。

        逻辑：
        1. 基线 = 基线表 + 达人表已处理（有 external_userid 的）
        2. 新增好友 = 当前好友 - 基线
        3. 获取新好友详情（含 add_time），按 add_time 排序
        4. 待检测记录按"已申请"时间排序
        5. 两边按时间顺序一一匹配
        6. 无待检测记录的新好友暂不加入基线（等下次轮询再匹配）
        """
        if not self.feishu:
            logger.error("未注入 feishu 客户端")
            return []

        all_passed = []
        for userid in self.watch_userids:
            # 1. 从基线表读取老好友 eid
            baseline_eids = self.feishu.get_baseline_eids(
                self.baseline_app_token,
                self.baseline_table_id)

            # 2. 从达人表读取已处理的 eid
            processed_eids = set()
            for src in self.sources:
                eids = self.feishu.get_known_eids(
                    src['app_token'], src['table_id'],
                    wecom_userid=userid)
                processed_eids.update(eids)

            # 3. 获取企微当前好友列表
            current_eids = set(self._get_contacts(userid))
            if not current_eids:
                continue

            # 4. 新增好友 = 当前 - 基线 - 已处理
            new_eids = current_eids - baseline_eids - processed_eids
            if not new_eids:
                logger.debug(f"{userid}: 无新增好友")
                continue

            # 5. 获取新好友详情（含 add_time），按 add_time 排序
            new_details = []
            for eid in new_eids:
                detail = self._get_detail(eid, userid)
                if detail:
                    new_details.append(detail)
            new_details.sort(key=lambda d: d.get("add_time", 0))

            # 6. 读取待检测记录（已按已申请时间排序）
            pending = []
            for src in self.sources:
                recs = self.feishu.get_pending_check(
                    src['app_token'], src['table_id'],
                    wecom_userid=userid)
                pending.extend(recs)
            # 跨表合并后重新排序
            pending.sort(key=lambda r: r.get("applied_time", ""))

            logger.info(
                f"{userid}: {len(new_details)} 个新好友, "
                f"{len(pending)} 条待检测")

            # 7. 昵称匹配 + 时间窗口过滤
            for detail in new_details:
                eid = detail["external_userid"]
                wx_name = detail.get("name", "")
                add_ts = detail.get("add_time", 0)

                if not pending:
                    logger.info(
                        f"新好友 {wx_name}({eid}) 无待检测记录，"
                        "保留待下次匹配")
                    continue

                # 查找昵称匹配的记录
                best_match = None
                best_match_idx = -1

                for idx, rec in enumerate(pending):
                    search_name = rec.get('search_name', '')
                    applied_ts = parse_applied_time(rec.get('applied_time', ''))
                    time_diff = abs(add_ts - applied_ts) if applied_ts > 0 else float('inf')

                    # 条件1：昵称匹配
                    if not fuzzy_match_name(wx_name, search_name, self.similarity_threshold):
                        continue

                    # 条件2：时间窗口（宽松，只排除明显错误的）
                    if time_diff > self.time_window:
                        logger.warning(
                            f"昵称匹配但时间差过大: {wx_name} -> {rec.get('name')}, "
                            f"时间差={time_diff}秒 > {self.time_window}秒")
                        continue

                    # 找到匹配
                    best_match = rec
                    best_match_idx = idx
                    logger.info(
                        f"匹配成功: {wx_name}(add={add_ts}) -> {rec.get('name')}(applied={applied_ts}), "
                        f"时间差={time_diff}秒, 昵称: {wx_name} ≈ {search_name}")
                    break

                if best_match:
                    # 从待检测列表中移除
                    pending.pop(best_match_idx)

                    # 写回飞书
                    self.feishu.mark_passed(
                        best_match['app_token'], best_match['table_id'],
                        best_match['record_id'])
                    self.feishu.write_external_userid(
                        best_match['app_token'], best_match['table_id'],
                        best_match['record_id'], eid)
                    self.feishu.update_field(
                        best_match['app_token'], best_match['table_id'],
                        best_match['record_id'], "微信昵称", wx_name)

                    best_match['external_userid'] = eid
                    best_match['wx_name'] = wx_name
                    all_passed.append(best_match)
                else:
                    logger.info(
                        f"无匹配: {wx_name}(add={add_ts}), "
                        f"原因: 昵称不匹配或时间差过大，保留待下次轮询")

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
