# Step2 技术文档：轮询 API 检测新增好友

## 方案变更

原方案用企业微信回调（Flask + Cloudflare Tunnel），但回调域名必须和企业绑定，走不通。
改为影刀类似的方案：定时轮询企业微信 API 获取好友列表，对比发现新增。

## 架构

```
每 5 分钟
    ↓
调用 externalcontact/list 获取当前好友列表
    ↓
对比 known_contacts.json（上次的列表）
    ↓
新增好友 → 查详情 → 写入 pending_tasks.json
    ↓
Step3 读取队列 → 执行拉群
```

## API 说明

### 获取 access_token

```
GET https://qyapi.weixin.qq.com/cgi-bin/gettoken
    ?corpid=CORP_ID&corpsecret=SECRET
```

返回 `access_token`，有效期 7200 秒，代码内带缓存。

### 获取外部联系人列表

```
GET https://qyapi.weixin.qq.com/cgi-bin/externalcontact/list
    ?access_token=TOKEN&userid=USERID
```

返回 `external_userid` 数组（该成员的所有外部联系人）。

### 获取联系人详情

```
GET https://qyapi.weixin.qq.com/cgi-bin/externalcontact/get
    ?access_token=TOKEN&external_userid=EXTERNAL_USERID
```

返回名称、头像、类型等信息。

## 权限要求

- 自建应用需有「客户联系」权限
- 应用添加到「客户联系 → 可调用接口的应用」
- 监听的成员需在「客户联系」使用范围内

## 文件说明

| 文件 | 用途 |
|------|------|
| `poll_contacts.py` | 轮询主程序 |
| `known_contacts.json` | 已知联系人（运行时生成） |
| `pending_tasks.json` | 新好友任务队列（Step3 消费） |
| `callback_server.py` | 旧回调方案（已弃用，保留参考） |
| `lib/` | 旧方案的加解密库（已弃用） |

## 运行

```bash
python step2/poll_contacts.py
```

首次运行会初始化已知好友列表（不触发任务），之后每 5 分钟检测一次。

## 配置项

在 `poll_contacts.py` 顶部修改：

| 配置 | 默认值 | 说明 |
|------|--------|------|
| `WATCH_USERIDS` | `["YuZhiJiang"]` | 监听的企业成员 |
| `POLL_INTERVAL` | `300` | 轮询间隔（秒） |
