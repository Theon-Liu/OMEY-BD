# Step2 技术文档：飞书字段驱动的好友通过检测

## 方案

从飞书读取"已申请非空 & 已拉群为空"的记录，调用企微 API 获取好友列表，
按达人名称匹配企微好友，匹配成功则写"已通过"时间 + external_userid。

## 架构

```
每 5 分钟 (poll.interval 可配置)
    ↓
PollService.poll_once()
    ↓
飞书 get_pending_check() → 已申请非空 & 已拉群为空的记录
    ↓
企微 externalcontact/list → 获取好友列表
    ↓
企微 externalcontact/get → 批量获取详情 → {name: eid} 映射
    ↓
名称匹配 → 写飞书"已通过"时间 + "external_userid"
    ↓
Step3 从飞书读取"已通过非空 & 已拉群为空" → 执行拉群
```

## PollService 类

```python
class PollService:
    def __init__(self, config: dict, feishu=None)
    def poll_once(self) -> list[dict]  # 返回新通过的记录
    def run_loop(self)                  # 独立运行的循环
    def stop(self)                      # 停止信号
```

配置来源：`config.yaml` 的 `wecom`、`poll`、`add_friend.sources` 节。

## 名称匹配策略

1. 获取企微好友列表 → 批量获取详情 → 构建 `{name: eid}` 映射
2. 遍历飞书待检测记录
3. 用飞书"达人名称"在映射中查找
4. 找到 → 写"已通过" + "external_userid"
5. 找不到 → 跳过（下次轮询再检测）

## 飞书字段状态机

```
空/空/空 → Step1 → 已申请/空/空 → Step2 → 已申请/已通过/空 → Step3 → 已申请/已通过/已拉群
```

## API 说明

### 获取 access_token
```
GET /cgi-bin/gettoken?corpid=CORP_ID&corpsecret=SECRET
```

### 获取外部联系人列表
```
GET /cgi-bin/externalcontact/list?access_token=TOKEN&userid=USERID
```

### 获取联系人详情
```
GET /cgi-bin/externalcontact/get?access_token=TOKEN&external_userid=EID
```

## 权限要求

- 自建应用需有「客户联系」权限
- 应用添加到「客户联系 → 可调用接口的应用」
- 监听的成员需在「客户联系」使用范围内
- IP 白名单：externalcontact/* 接口需添加出口 IP
