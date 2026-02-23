# 企业微信加 KOL 自动化机器人

## 项目简介

企业微信 BD 自动化工具，技术路线对标影刀 RPA：API 能做的用 API，API 做不到的用 GUI 自动化。
统一入口 `main.py` 提供 Tkinter GUI，集成三个 Step + 飞书读写 + 日志系统。

## 技术路线

```
企业微信 API（结构化数据，稳定可靠）
  ├── 好友列表轮询（检测新增好友）
  ├── 联系人详情（获取客户信息）
  └── Token 缓存（进程内，7200s 有效期）

pyautogui GUI 自动化（API 覆盖不到的操作）
  ├── 加好友（搜索手机号 → 发送申请）
  └── 拉群（搜索好友 → 邀请入群 → 发送话术）

飞书多维表格 API
  ├── 读取待申请手机号（Step1 数据源）
  ├── 回写已申请/已通过/已拉群状态 + external_userid
  ├── 查询待检测记录（Step2）/ 待拉群记录（Step3）
  ├── 读取话术文字 + 下载附件（Step3）
  └── FeishuClient 统一封装

OpenCV 模板匹配
  ├── 两阶段自适应缩放（粗扫 0.5~4.0 + 细搜 ±0.5）
  ├── 灰度回退（彩色失败自动转灰度匹配）
  ├── color_only 模式（禁用灰度回退，靠颜色区分相似模板）
  └── 缩放比例缓存（首次锁定，会话内复用）
```

**原则**：能用 API 就不用 GUI，GUI 只补 API 的盲区。

## 项目分步

| Step | 功能 | 技术方案 | 状态 |
|------|------|---------|------|
| Step1 | 自动加好友 | pyautogui + OpenCV 自适应模板匹配 | 已完成，含已是好友检测 |
| Step2 | 检测好友通过 | 企微 API 轮询 + 飞书字段匹配 | 已完成，飞书字段驱动 |
| Step3 | 自动拉群+话术 | pyautogui + 模板匹配 + 飞书监听 | 已完成，飞书字段驱动 |
| 统一入口 | GUI 集成 | Tkinter + 多线程 + 日志系统 | 已完成 |
| 飞书集成 | 数据读写 | FeishuClient 统一封装 | 已完成 |

## 数据流（飞书字段驱动）

```
飞书字段: 已申请 / 已通过 / 已拉群 / 操作微信 / 微信昵称

空/空/空/空/空 → Step1 加好友 → 已申请/空/空/userid/空
    → Step2 检测通过 → 已申请/已通过/空/userid/微信昵称 (+ external_userid)
    → Step3 拉群 → 已申请/已通过/已拉群/userid/微信昵称
```

所有状态通过飞书多维表格字段驱动，无本地状态文件。
程序停止再重启时，从飞书读取当前状态继续执行。

## 多企微账号支持

通过飞书"操作微信"字段区分达人归属，支持多个企微账号轮流操作：
- GUI 顶部下拉框选择当前操作微信（来自 config.poll.watch_userids）
- Step1 只读取"操作微信为空"的记录，加好友后写入当前 userid
- Step2 按每个 userid 独立轮询，匹配成功写入"微信昵称"（纯 API，不依赖 GUI 选择）
- Step3 只处理当前选中 userid 的待拉群记录，用"微信昵称"搜索好友

## 方案演进记录

1. 最初用 AI 视觉模型（Claude Sonnet）定位按钮 → 坐标不稳定，改为 OpenCV 模板匹配
2. Step2 原方案用企业微信 API 回调（Flask + Cloudflare Tunnel）→ 域名必须企业绑定，走不通
3. Step2 改为影刀方案：轮询 API 获取好友列表，对比发现新增
4. 模板匹配固定 scales 列表 → 4K 显示器匹配失败 → 改为两阶段自适应缩放算法
5. 彩色模板匹配按钮选中/未选中状态不一致 → 添加灰度回退机制
6. 飞书 POST /records/search 返回 0 结果 → 改回 GET /records + 客户端过滤
7. Step3 一次性执行 → 改为持续监听飞书待拉群记录
8. Step2/Step3 本地文件衔接（pending_tasks.json + known_contacts.json）→ 改为飞书字段驱动状态机
9. 单企微账号 → 多企微支持：飞书"操作微信"字段区分归属，Step2 按 userid 独立轮询
10. Step1 添加/已添加误判 → color_only 模式靠颜色区分蓝色"添加"和灰色"已添加"
11. Step1 移除多余的 btn_search_input 步骤（7步→6步），弹窗打开后焦点已在搜索框
12. Step2 写入"微信昵称"字段，Step3 用微信昵称搜索好友（达人名称≠微信名）
13. Step3 添加 stopped 中断机制，每步检查标志位，支持随时停止

## 统一入口 GUI

```
┌─────────────────────────────────────────┐
│  企业微信 BD 自动化工具                    │
├─────────────────────────────────────────┤
│ 全局控制  [一键执行全部] [全部终止] 操作微信:[▼ LiGang] │
├─────────────────────────────────────────┤
│ Step1 加好友  [一键执行] [读取飞书] [批量添加] [停止] │
├─────────────────────────────────────────┤
│ Step2 检测通过  [开始轮询] [停止轮询]       │
├─────────────────────────────────────────┤
│ Step3 拉群+话术 [一键执行] [刷新话术] [执行拉群] [停止] │
├─────────────────────────────────────────┤
│ 日志（仅显示关键信息和错误）               │
└─────────────────────────────────────────┘
```

一键执行流程：读取飞书 → Step1 加好友 + Step2 轮询并行 → Step1 完成后启动 Step3 持续监听。

## 目录结构

```
wechat_co_add_kol/
├── CLAUDE.md              # 本文件
├── README.md              # 用户说明
├── config.yaml            # 统一配置（所有 Step 共用）
├── main.py                # 统一入口 GUI（Tkinter）
├── feishu_client.py       # 飞书多维表格 API 封装
├── logs/                  # 日志目录
│   └── wecom_bot.log      # 单日志文件（详细调试信息）
├── step1/                 # 自动加好友（GUI 自动化）
│   ├── flow.py            # 6步加好友流程（自适应模板匹配 + color_only 检测）
│   ├── actions.py         # pyautogui 操作封装（贝塞尔曲线、随机延迟）
│   ├── window.py          # 窗口管理（mss 截图、DPI 感知）
│   ├── templates/         # UI 模板图片
│   └── TECHNICAL.md       # Step1 技术文档
├── step2/                 # 检测好友通过（API 轮询 + 飞书字段）
│   ├── poll_contacts.py   # PollService 类（飞书字段驱动）
│   └── TECHNICAL.md       # Step2 技术文档
├── step3/                 # 自动拉群（GUI 自动化 + 飞书监听）
│   ├── flow.py            # 6步拉群流程 + 话术发送
│   ├── feishu.py          # 飞书话术读取模块
│   ├── templates/         # UI 模板图片
│   └── TECHNICAL.md       # Step3 技术文档
└── use_api/               # AI 视觉方案备份
```

## 日志系统

- 单文件 `logs/wecom_bot.log`，客户遇到问题只需发送此文件
- 格式：`HH:MM:SS [LEVEL] ThreadName | message`
- GUI 日志区只显示关键信息和错误，不显示调试细节
- `StdoutRedirector` 捕获所有 print() 到文件日志（不刷 GUI）
- 各模块通过 `logging.getLogger("wecom_bot.xxx")` 统一输出

## 凭证

- CorpID: `wwee3df24b450051ae`
- AgentID: `1000019`
- Secret: `FR3yf2zvO42ttm730TVhmR0CtwJYp_TsozeILDgX2jM`
- 监听成员: `LiGang`
- 飞书应用: `cli_a903d3c1d0719bc2`

## 待办

- [ ] Step1 端到端测试加好友流程
- [ ] Step3 截取模板图片（3个 PNG：search、invite、confirm）
- [ ] Step3 端到端测试拉群流程
- [ ] 解决动态 IP 问题（IP 段白名单或云服务器代理）
- [ ] PyInstaller 打包统一入口
