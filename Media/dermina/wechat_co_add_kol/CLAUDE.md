# 企业微信加 KOL 自动化机器人

## 项目简介

企业微信 BD 自动化工具，技术路线对标影刀 RPA：API 能做的用 API，API 做不到的用 GUI 自动化。

## 技术路线

```
企业微信 API（结构化数据，稳定可靠）
  ├── 好友列表轮询（检测新增好友）
  ├── 联系人详情（获取客户信息）
  ├── 发送欢迎语（WelcomeCode）
  ├── 客户标签管理
  ├── 客户群管理（建群、群成员）
  └── 消息推送（应用消息、群机器人）

pyautogui GUI 自动化（API 覆盖不到的操作）
  ├── 加好友（搜索手机号 → 发送申请）
  ├── 拉群（选择客户 → 邀请入群）
  └── 其他 GUI 操作
```

**原则**：能用 API 就不用 GUI，GUI 只补 API 的盲区。

## 项目分步

| Step | 功能 | 技术方案 | 状态 |
|------|------|---------|------|
| Step1 | 自动加好友 | pyautogui + OpenCV 模板匹配 | 代码完成，待端到端测试 |
| Step2 | 检测好友通过 | 企业微信 API 轮询（5分钟） | API 已验证可用，LiGang 34个联系人 |
| Step3 | 自动拉群 | pyautogui + 模板匹配（复用 Step1） | 代码完成，待模板图片截取 |

## 方案演进记录

1. 最初用 AI 视觉模型（Claude Sonnet）定位按钮 → 坐标不稳定，改为 OpenCV 模板匹配
2. Step2 原方案用企业微信 API 回调（Flask + Cloudflare Tunnel）→ 域名必须企业绑定，走不通
3. Step2 改为影刀方案：轮询 API 获取好友列表，对比发现新增

## 企业微信 API 能力全景

以下 API 均可直接调用，不需要 GUI 操作：

| 类别 | API | 说明 |
|------|-----|------|
| 客户联系 | `externalcontact/list` | 获取外部联系人列表 |
| 客户联系 | `externalcontact/get` | 获取联系人详情 |
| 客户联系 | `externalcontact/send_welcome_msg` | 发送欢迎语 |
| 客户标签 | `externalcontact/mark_tag` | 给客户打标签 |
| 客户群 | `externalcontact/groupchat/list` | 客户群列表 |
| 客户群 | `externalcontact/groupchat/get` | 群详情 |
| 消息推送 | `message/send` | 应用消息推送 |
| 会话存档 | `msgaudit/get_permit_user_list` | 聊天记录（需额外开通，按人收费） |

**权限前提**：自建应用需开通「客户联系」，成员需在使用范围内。
**IP 白名单**：`externalcontact/*` 接口需要在应用设置中添加出口 IP。

## 目录结构

```
wechat_co_add_kol/
├── CLAUDE.md              # 本文件
├── README.md              # 用户说明
├── step1/                 # 自动加好友（GUI 自动化）
│   ├── main.py            # 主程序入口 + GUI
│   ├── flow.py            # 7步加好友流程（OpenCV 模板匹配）
│   ├── actions.py         # pyautogui 操作封装（贝塞尔曲线、随机延迟）
│   ├── window.py          # 窗口管理（mss 截图、DPI 感知）
│   ├── templates/         # UI 模板图片
│   ├── config.yaml        # 配置
│   └── TECHNICAL.md       # Step1 技术文档
├── step2/                 # 检测好友通过（API 轮询）
│   ├── poll_contacts.py   # 轮询主程序（每5分钟）
│   ├── known_contacts.json # 已知联系人（运行时生成）
│   ├── pending_tasks.json # 新好友队列（Step3 消费）
│   ├── callback_server.py # 旧回调方案（已弃用）
│   └── TECHNICAL.md       # Step2 技术文档
├── step3/                 # 自动拉群（GUI 自动化）
│   ├── main.py            # 主程序入口 + GUI（读取 pending_tasks.json）
│   ├── flow.py            # 6步拉群流程（复用 Step1 的 WindowManager/Actions）
│   ├── templates/         # UI 模板图片（待截取）
│   └── config.yaml        # 配置（固定成员、队列路径）
├── use_api/               # AI 视觉方案备份
└── tools/                 # 打包脚本
```

## 凭证

- CorpID: `wwee3df24b450051ae`
- AgentID: `1000019`
- Secret: `FR3yf2zvO42ttm730TVhmR0CtwJYp_TsozeILDgX2jM`
- 监听成员: `LiGang`

## 待办

- [ ] Step1 端到端测试加好友流程
- [ ] Step3 截取模板图片（6个 PNG）
- [ ] Step3 端到端测试拉群流程
- [ ] 解决动态 IP 问题（IP 段白名单或云服务器代理）
