## 企业微信 API + RPA 自动化开发经验

- **来源**：自己（dermina 项目实战）
- **日期**：2026-02-13
- **领域**：企业微信自动化
- **置信度**：高（全部实际验证）

### 内容

#### 1. 技术路线选择：API + GUI 混合（对标影刀 RPA）

影刀 RPA 的企业微信自动化本质就是两层：
- **有 API 的操作** → 直接调企业微信官方 API
- **没 API 的操作** → GUI 自动化（模拟鼠标键盘）

我们用同样的技术原理可以实现影刀的所有功能，没有技术壁垒。
影刀的真正壁垒是产品化（可视化编排、异常处理、多账号管理），不是技术。

#### 2. 个人微信 vs 企业微信自动化

个人微信自动化生态已被腾讯系统性打击（2026年初）：
- WeChatFerry（Hook）：因"不可抗因素"停更
- Gewechat（iPad协议）：因"法律原因"停更
- ntchat：2023年停止

企业微信自动化风险低得多：
- API 是官方提供的，合法合规
- GUI 操作（pyautogui）只是模拟鼠标键盘，不侵入进程
- 企业微信设计上就是给企业批量管理客户用的

#### 3. 企业微信 API 能力边界

| 能用 API | 不能用 API（需 GUI） |
|----------|---------------------|
| 获取外部联系人列表/详情 | 搜索手机号加好友 |
| 发送欢迎语 | 直接拉客户进群 |
| 客户标签管理 | 创建客户群 |
| 获取客户群列表/详情 | |
| 创建内部群聊（appchat） | |
| 应用消息推送 | |
| 会话存档/聊天记录（需额外开通） | |

关键区分：`appchat/create` 只能建内部群（企业成员），不能拉外部客户。

#### 4. 企业微信 API 开通踩坑全记录

**IP 白名单死循环问题**：

`externalcontact/*` 接口要求 IP 白名单 → 配 IP 白名单要求先配可信域名或消息服务器 URL → 可信域名/URL 要求域名备案主体与企业主体一致。

解决方案：
1. 找到企业已备案的域名（企业微信后台 → 我的企业 → 企业信息 → 企业域名）
2. 在该域名服务器根目录放企业微信验证文件（`WW_verify_xxx.txt`）
3. 验证通过后才能配 IP 白名单
4. 如果根域名打不开，试子域名（如 `zeus.omey.com.cn`）

**动态 IP 问题**：

家庭宽带出口 IP 会变（如 `180.164.150.97` → `180.164.78.238`），IP 变了 API 就报 60020。
解决方案：白名单填 IP 段，或用固定 IP 的云服务器做代理。

**权限配置**：

- 自建应用需在「客户联系 → API → 可调用接口的应用」中添加
- 否则报 48002（api forbidden）
- userid 必须是后台通讯录里的实际账号（如 `LiGang`），不是自己起的名字

#### 5. 好友通过检测方案演进

| 方案 | 结果 |
|------|------|
| 企业微信 API 回调（Flask + Cloudflare Tunnel） | 失败：回调 URL 域名也要企业主体一致 |
| 影刀方案：轮询 API 获取好友列表对比 | 成功：`externalcontact/list` 每5分钟轮询 |

### 应用场景

- 企业微信 BD 自动化（加好友、检测通过、拉群）
- 任何需要对接企业微信 API 的项目
- 评估 RPA 工具（影刀等）vs 自研的决策

### 相关

- 项目：dermina/wechat_co_add_kol
- 人物：XiaoXiaoHu（欧美药妆 CEO）、LiGang（企业微信成员）
- 企业：杭州鸥美商贸有限公司（CorpID: wwee3df24b450051ae）

---

## GUI 自动化调试经验（pyautogui + OpenCV）

- **来源**：自己（dermina 项目实战）
- **日期**：2026-02-13
- **置信度**：高（反复踩坑验证）

### 内容

#### 1. Python 模块热重载问题（最常见坑）

修改被 import 的模块（如 flow.py）后，必须关闭 Tkinter GUI 程序重新启动。
Python 不会热重载已导入的模块，不重启就一直跑旧代码。

**排查优先级**：修改代码后行为没变化 → 第一时间问"程序重启了吗？"，不要先改代码。

#### 2. 企业微信弹窗焦点规律

- 弹窗（如发起群聊）打开后，搜索框默认有焦点，直接 Ctrl+V 粘贴即可
- 不要用模板匹配去点击弹窗搜索框，截屏过程会导致焦点丢失
- 规律：任何截屏操作（mss.grab）虽然不移动鼠标，但模板匹配后的 click() 会用贝塞尔曲线移动鼠标，如果弹窗已经打开，鼠标移动会导致焦点从搜索框转移

#### 3. 搜索结果用键盘而非模板匹配

企业微信搜索框输入后，按 Enter 直接进入第一个搜索结果。
不要用模板匹配搜索结果，因为每次搜索的人名不同，模板无法复用。

#### 4. 调试方法论

当代码逻辑看起来没问题但行为异常时，排查顺序：
1. **操作层面**：程序是否重启？文件是否被其他进程修改？状态是否被重置？
2. **环境层面**：窗口焦点在哪？鼠标位置对不对？弹窗是否完全加载？
3. **代码层面**：最后才深入代码逻辑

### 应用场景

- 任何 pyautogui + Tkinter 的 GUI 自动化项目调试
- 企业微信 RPA 开发
- 类似的桌面自动化场景（鼠标/键盘模拟）

---

## PyInstaller 打包踩坑经验

- **来源**：自己（dermina 项目实战）
- **日期**：2026-02-23
- **置信度**：高（实际验证）

### 内容

#### 1. frozen 模式下 importlib 文件路径导入失败

`importlib.util.spec_from_file_location(name, "step1/flow.py")` 在 PyInstaller frozen 模式下会崩溃，因为 .py 文件不存在于磁盘（已编译进 archive）。

解决方案：条件导入
```python
if getattr(sys, 'frozen', False):
    from flow import WeComFlow  # frozen: 模块已打包
else:
    # 源码: 文件路径加载（避免同名模块冲突）
    spec = importlib.util.spec_from_file_location(...)
```

适用场景：项目中有同名模块（如 step1/flow.py 和 step3/flow.py），源码模式需要文件路径区分，frozen 模式直接 import。

#### 2. Tkinter 布局控件被挤掉

`side=LEFT` 的按钮和 `side=RIGHT` 的 label 混用时，如果中间再插入 `side=LEFT` 的控件（如 Spinbox），窗口宽度不够时中间控件会被挤掉不显示。

解决方案：把 Spinbox 也放到 `side=RIGHT` 一侧，和其他右侧 label 排在一起。RIGHT 的 pack 顺序是从右往左，所以先 pack 的在最右边。

#### 3. exe 运行时 dll 被锁定

PyInstaller 打包的 exe 运行中，`_internal/` 下的 dll 和 pyd 文件会被进程锁定。此时 `cp -r` 覆盖 exe 目录会报 "Device or resource busy"。

解决方案：必须先关闭 exe 进程再复制新版本。

#### 4. step2/__init__.py 必须存在

`from step2.poll_contacts import PollService` 要求 step2 是一个 Python package。如果缺少 `__init__.py`，PyInstaller 打包后 import 会失败。

### 应用场景

- PyInstaller 打包含多个同名子模块的项目
- Tkinter GUI 布局调试
- 任何 PyInstaller onedir 模式的打包和部署
