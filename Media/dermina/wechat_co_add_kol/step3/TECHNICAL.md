# Step3 技术文档：自动拉群 + 发送话术

## 方案概述

从飞书读取"已通过非空 & 已拉群为空 & 操作微信==当前userid"的记录，
用微信昵称（而非达人名称）搜索好友，自动拉群、发送话术。
拉群成功后写飞书"已拉群"字段。复用 Step1 的 GUI 自动化基础设施。

## 架构

```
飞书 get_pending_group(userid) → 该 userid 的待拉群记录
    ↓
main.py _group_process_once() 逐个处理
    ↓
搜索名 = 微信昵称 || 达人名称（优先微信昵称）
    ↓
GroupFlow.create_group(搜索名, message_text, send_file)
    ↓ 每步检查 stopped 标志
拉群成功 → 飞书写"已拉群"时间
拉群失败 → 跳过，下次轮询重试
```

## 飞书字段状态机

```
已申请/已通过/空/userid → Step3 → 已申请/已通过/已拉群/userid
```

### 微信昵称搜索

Step3 搜索好友时优先使用"微信昵称"字段（Step2 从企微 API 获取并写入），
如果微信昵称为空则回退到"达人名称"。这是因为达人名称（如抖音昵称）
和微信昵称可能不同，用达人名称搜索可能找不到好友。

## 持续监听机制

- 每 `group.poll_interval`（默认 30s）从飞书查询一次待拉群记录
- 有待拉群记录就逐个执行
- 拉群成功后立即写飞书"已拉群"字段
- 首次启动自动刷新飞书话术（如果尚未加载）
- 支持可中断等待，点"停止"立即响应（`GroupFlow.stopped` 标志）

## 中断机制

`GroupFlow.stopped` 标志在 `create_group` 每个步骤前检查：
- 外部设置 `group_flow.stopped = True` 后，当前步骤完成即退出
- 启动拉群时重置 `stopped = False`
- "全部终止"同时设置 Step1/Step3 的 stopped 标志

## 拉群流程（6 步）

```
1. btn_search.png      → 点击企业微信搜索框
   ↓ (type_chinese 输入微信昵称)
2. press('enter')      → 进入第一个搜索结果的聊天窗口
   ↓ (等 2-3.5s)
3. btn_invite.png      → 点击右上角"邀请入群"图标
   ↓ (等 3-4s 弹窗加载)
4. type_chinese(成员名) → 弹窗搜索框默认有焦点，直接粘贴
   ↓ (等 1.5-2.5s)
5. press('enter')      → 勾选第一个搜索结果
   ↓ (Ctrl+A → Delete 清空，循环下一个成员)
6. btn_confirm.png     → 点击"完成"建群
```

建群后等待 4-5s（建群会卡 2s 左右），再发送话术文字（type_chinese + Enter）
和附件（paste_file + Enter）。每步前检查 `stopped` 标志。

## 话术读取

`step3/feishu.py` 的 `fetch_message(config)` 从飞书多维表格读取：
- 话术文字：`话术` 字段
- 话术附件：`话术附件` 字段，下载到 `step3/attachments/`

## 配置项

```yaml
group:
  fixed_members: ["胡晓笑"]
  poll_interval: 30
message:
  bitable_app_token: "..."
  bitable_table_id: "..."
```
