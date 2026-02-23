# Step3 技术文档：自动拉群 + 发送话术

## 方案概述

从飞书读取"已通过非空 & 已拉群为空"的记录，自动拉群、发送话术。
拉群成功后写飞书"已拉群"字段。复用 Step1 的 GUI 自动化基础设施。

## 架构

```
飞书 get_pending_group() → 已通过非空 & 已拉群为空的记录
    ↓
main.py _group_process_once() 逐个处理
    ↓
GroupFlow.create_group(friend_name, message_text, send_file)
    ↓
拉群成功 → 飞书写"已拉群"时间
拉群失败 → 跳过，下次轮询重试
```

## 飞书字段状态机

```
已申请/已通过/空 → Step3 → 已申请/已通过/已拉群
```

## 持续监听机制

- 每 `group.poll_interval`（默认 30s）从飞书查询一次待拉群记录
- 有待拉群记录就逐个执行
- 拉群成功后立即写飞书"已拉群"字段
- 首次启动自动刷新飞书话术（如果尚未加载）
- 支持可中断等待，点"停止"立即响应

## 拉群流程（6 步）

```
1. btn_search.png      → 点击企业微信搜索框
   ↓ (type_chinese 输入好友名称)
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

建群后发送话术文字（type_chinese + Enter）和附件（paste_file + Enter）。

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
