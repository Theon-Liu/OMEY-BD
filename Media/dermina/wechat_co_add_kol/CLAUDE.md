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

GUI 自动化（API 覆盖不到的操作）
  ├── UIA 方案（推荐）：pywinauto 控件定位，稳定可靠
  │   ├── step1_uia：加好友流程
  │   └── step3_uia：拉群+话术流程
  └── 图像方案（备用）：pyautogui + OpenCV 模板匹配
      ├── step1：加好友流程
      └── step3：拉群流程

飞书多维表格 API
  ├── 读取待申请手机号（Step1 数据源）
  ├── 回写已申请/已通过/已拉群状态 + external_userid
  ├── 查询待检测记录（Step2）/ 待拉群记录（Step3）
  ├── 读取话术文字 + 下载附件（Step3）
  └── FeishuClient 统一封装

OpenCV 模板匹配（图像方案使用）
  ├── 两阶段自适应缩放（粗扫 0.5~4.0 + 细搜 ±0.5）
  ├── 灰度回退（彩色失败自动转灰度匹配）
  ├── color_only 模式（禁用灰度回退，靠颜色区分相似模板）
  └── 缩放比例缓存（首次锁定，会话内复用）
```

**原则**：能用 API 就不用 GUI，GUI 优先用 UIA 控件定位，图像匹配作为备用。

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
- Step1 每日上限通过 GUI Spinbox 设置（默认 20），每个 userid 独立计数（`added_today = {userid: count}`）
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
14. daily_limit 从 config.yaml 移到 GUI Spinbox，每个操作微信独立计数（added_today 改为 dict）
15. PyInstaller frozen 模式下 `Path(__file__).parent` 指向 `_internal/` 而非原始子目录，模板路径必须用 `sys._MEIPASS` 拼接
16. `_fetch_phones_sync` 无 try/except，飞书 API 异常在后台线程被吞掉，GUI 静默显示 0 条。加异常处理 + `_log_exception`
17. PyInstaller 未显式包含 certifi，打包后 HTTPS 请求可能 SSLError。build.bat 添加 `--hidden-import certifi`
18. `cv2.imread()` 不支持中文路径（Windows 下静默返回 None）。改用 `np.fromfile(path, np.uint8)` + `cv2.imdecode()` 读取模板
19. 一键更新功能：GitHub Releases API 检查版本 → 下载 zip → 生成 `_update.bat` 替换 → 重启。exe 运行时无法替换自身，必须通过外部 bat 脚本
20. GitHub 镜像代理（ghfast.top / gh-proxy.com）只支持文件下载，不支持 API 代理（返回 403）。API 请求必须直连，仅文件下载走镜像
21. 报告问题从 SMTP 邮件改为 GitHub Issue（163 邮箱 SMTP 有 IP 白名单限制，客户 IP 不在白名单导致 535 认证失败）
22. `_update.bat` 编码问题：bat 文件用 GBK 编码写入，但 `chcp 65001` 把 cmd 切到 UTF-8 模式，导致中文路径（如"达播SOP"）乱码。修复：移除 `chcp 65001`，保持 GBK 编码一致
23. 客户 125% DPI（1920x1080 + DPI 120）下模板匹配分数普遍偏低（0.76~0.88），自适应缩放解决尺寸差异但无法消除 DPI 渲染差异（抗锯齿、字体渲染）。所有默认阈值从 0.8 降到 0.6
24. Step2 盲分配问题：原逻辑把无待检测记录的新好友直接加入基线表，导致程序重启后检测不到已通过的好友。修复：(1) 获取企微 `add_time` 排序新好友；(2) 飞书"已申请"改为秒级时间戳排序待检测记录；(3) 按时间顺序一一匹配；(4) 无法匹配的新好友不再加入基线，等下次轮询继续尝试
25. **UIA 模块打包缺失**：配置 `use_uia: true` 和代码逻辑都正确，但打包后 `step1_uia` 和 `step3_uia` 目录未被包含，导致运行时导入失败回退到图像方案。根因：`--hidden-import` 只能导入 Python 模块，不能打包目录。修复：build.bat 添加 `--add-data "%ROOT%\step1_uia;step1_uia"` 和 `--add-data "%ROOT%\step3_uia;step3_uia"`。**教训**：打包后问题优先检查打包输出文件结构，而非反复修改代码添加日志
26. **Step3 UIA 控件名错误**：进入聊天窗口后无法点击邀请入群按钮。根因：代码查找 `create_group_btn`/`invite_btn`/`group_btn` 均不存在，实际控件名为 `add_user_button`（Tree 类型）。修复：通过 UIA 调试工具扫描控件树，确认正确控件名并更新代码。同时改进错误提示，明确告知用户需要启动企业微信
27. **Step3 完成按钮和 hotkey 错误**：(1) 选择成员后无法点击"完成"按钮，实际控件名为 `okbtn`（Tree 类型）而非 `confirm_btn`；(2) `_hotkey('ctrl', 'a')` 报错 `ord() expected a character, but string of length 4 found`，根因是 `key_map.get()` 的默认值逻辑有缺陷。修复：(1) 通过测试脚本确认控件名为 `okbtn`；(2) 改进 `_hotkey` 方法，添加长度检查和明确的键映射
28. **Step3 完成按钮在独立弹窗中**："发起群聊"是独立窗口（`weWorkSelectUser`），不是主窗口子控件。控件树需要激活才能暴露（点击窗口或用影刀识别）。修复：(1) 添加 `_get_popup_window` 方法查找并激活弹窗；(2) 在弹窗中查找 `okbtn` 并点击；(3) 添加详细错误提示和控件扫描；(4) 改进 UIA 调试功能，扫描主窗口和弹窗，所有控件写入日志文件，前端只显示摘要和缺失的关键控件

## 统一入口 GUI

```
┌─────────────────────────────────────────┐
│  企业微信 BD 自动化工具                    │
├─────────────────────────────────────────┤
│ 全局控制  [一键执行全部] [全部终止] 操作微信:[▼ LiGang] v1.1.8 [检查更新] [报告问题] │
├─────────────────────────────────────────┤
│ Step1 加好友  [一键执行] [读取飞书] [批量添加] [停止]  上限:[20] │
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
├── config.yaml            # 统一配置（企微凭证、飞书凭证、轮询参数，不含 daily_limit）
├── main.py                # 统一入口 GUI（Tkinter）
├── feishu_client.py       # 飞书多维表格 API 封装
├── updater.py             # 一键更新模块（GitHub Releases 检查+下载+替换）
├── reporter.py            # 报告问题模块（创建 GitHub Issue 附带日志）
├── version.txt            # 版本号（纯文本，如 1.1.8）
├── logs/                  # 日志目录
│   └── wecom_bot.log      # 单日志文件（详细调试信息）
├── step1/                 # 自动加好友（GUI 自动化）
│   ├── flow.py            # 6步加好友流程（自适应模板匹配 + color_only 检测）
│   ├── actions.py         # pyautogui 操作封装（贝塞尔曲线、随机延迟）
│   ├── window.py          # 窗口管理（mss 截图、DPI 感知）
│   ├── templates/         # UI 模板图片
│   └── TECHNICAL.md       # Step1 技术文档
├── step1_uia/             # 自动加好友（UIA 控件定位版）
│   ├── flow.py            # WeComFlowUIA 类
│   └── TECHNICAL.md       # Step1 UIA 技术文档
├── step2/                 # 检测好友通过（API 轮询 + 飞书字段）
│   ├── poll_contacts.py   # PollService 类（飞书字段驱动）
│   └── TECHNICAL.md       # Step2 技术文档
├── step3/                 # 自动拉群（GUI 自动化 + 飞书监听）
│   ├── flow.py            # 6步拉群流程 + 话术发送
│   ├── feishu.py          # 飞书话术读取模块
│   ├── templates/         # UI 模板图片
│   └── TECHNICAL.md       # Step3 技术文档
├── step3_uia/             # 自动拉群（UIA 控件定位版）
│   ├── flow.py            # GroupFlowUIA 类
│   └── TECHNICAL.md       # Step3 UIA 技术文档
├── package/               # 打包配置
│   └── build.bat          # PyInstaller 打包脚本
├── exe/                   # 打包输出（wecom_bot.exe + config.yaml + 操作手册.md）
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
- [x] PyInstaller 打包统一入口（exe/ 目录，含操作手册）
- [x] 多企微账号支持（操作微信字段 + GUI 选择器）
- [x] daily_limit 从 config 移到 GUI Spinbox（per-userid 独立计数）
- [x] 一键更新功能（GitHub Releases + 镜像加速）
- [x] 报告问题功能（GitHub Issue + 日志附带）
- [x] cv2.imread 中文路径修复（np.fromfile + cv2.imdecode）
- [x] 125% DPI 模板匹配阈值调优（默认 0.8 → 0.6）
- [x] _update.bat 编码修复（移除 chcp 65001）
- [x] UIA 模块打包修复（添加 --add-data 包含 step1_uia 和 step3_uia 目录）
