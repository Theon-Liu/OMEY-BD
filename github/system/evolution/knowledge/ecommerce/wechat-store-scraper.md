# 微信小店优选联盟 Scraper 踩坑记录

## micro-app Shadow DOM 导致 JS evaluate 失效

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店后台的达人广场页面使用 **micro-app 微前端框架**，内容渲染在 Shadow DOM 中：

```html
<micro-app name="findersquare"
  url="https://store.weixin.qq.com/shop/ssr/findersquare/find"
  shadowdom="true">
</micro-app>
```

**坑**：`page.evaluate("document.querySelectorAll('table')")` 返回 0，因为 JS evaluate 无法穿透 Shadow DOM。但页面上明明能看到表格数据。

**解决**：使用 Playwright locator（如 `page.locator("table tbody tr")`），Playwright 会自动穿透 Shadow DOM 查找元素。所有涉及 Shadow DOM 内元素的操作都必须用 locator，不能用 JS evaluate。

### 应用场景

任何使用 micro-app / Web Components / Shadow DOM 的 SPA 页面自动化。


## 弹窗关闭需要多策略组合 + 循环

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店后台有多种弹窗类型，且可能同时存在多个：
- `.weui-desktop-dialog` — 标准 weui 弹窗
- `.specail_msg_dialog` — 特殊消息弹窗（注意拼写错误是原始 class 名）
- `.in_page_logn_popup` — 页内登录弹窗
- `.feedback-form-modal` — 反馈表单弹窗
- `.v-transfer-dom` — Vue transfer-dom 容器

**坑1**：只处理一种弹窗类型，其他弹窗仍然遮挡页面。
**坑2**：关闭一个弹窗后，可能又弹出新的弹窗。
**坑3**：JS `btn.click()` 点击关闭按钮后弹窗可能不消失（Vue 状态未更新）。

**解决**：4 层策略组合：
1. Playwright locator 循环点击 `.weui-desktop-dialog__close-btn:visible`（最多 8 次）
2. JS 批量点击所有 `[class*="dialog"] [class*="close"]` 等选择器
3. Escape 键兜底
4. CSS `display:none !important` + JS `el.remove()` 终极兜底

### 应用场景

任何有复杂弹窗系统的后台页面自动化。


## Cookie 是 session cookie，浏览器关闭即失效

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店的 4 个关键 cookie（`biz_token`, `biz_ticket`, `biz_magic`, `biz_rand`）全部是 `expires=-1`（session cookie），浏览器关闭后立即失效。

**坑**：保存 cookie 到文件后，下次启动新浏览器实例加载 cookie，但 cookie 已经失效。页面只显示左侧菜单栏，主内容区不加载（`text_len=84`，只有菜单文字）。

**解决**：
1. 在 `load_cookies` 中检查 `biz_ticket` 是否为空，为空则判定失效
2. 失效时直接触发重新扫码登录流程
3. 每次登录成功后立即 `save_cookies`

**注意**：`biz_ticket` 在某些情况下值为空字符串，这是失效的标志。

### 应用场景

所有使用 session cookie 的网站自动化（微信系产品普遍如此）。


## innerText 为 0 不代表页面没加载

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

`document.body.innerText.length` 返回 84（只有侧边栏菜单文字），但页面实际上已经完全加载了达人列表。

**原因**：达人列表在 micro-app Shadow DOM 内部，`innerText` 无法获取 Shadow DOM 内的文本。`div.content-wrapper` 高度 2826px 但 `textLen=0`。

**坑**：用 `innerText.length` 作为页面加载完成的判断条件，导致误判为"未加载"，无限等待。

**解决**：用 Playwright locator 检测内容加载：
```python
await page.locator("table tbody tr").first.wait_for(
    state="attached", timeout=30000
)
```

### 应用场景

任何使用微前端/Shadow DOM 的 SPA 页面加载检测。


## Playwright force=True 的正确用法

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

`force=True` 跳过 Playwright 的 actionability 检查（是否被遮挡、是否可见等），直接对元素执行操作。

**坑**：以为 `force=True` 能点击任何元素，但实际上：
- 元素必须存在于 DOM 中
- 对于 `click(force=True)`，元素仍需要有尺寸（不能是 `display:none`）
- `:visible` 伪选择器过滤的是 CSS 可见性，和 `force` 无关

**正确用法**：
```python
# 先用 :visible 过滤出可见的关闭按钮
close_btn = page.locator(".weui-desktop-dialog__close-btn:visible")
# 再用 force=True 跳过"是否被其他元素遮挡"的检查
await close_btn.first.click(force=True, timeout=3000)
```

### 应用场景

弹窗互相遮挡、元素被 overlay 覆盖等场景。


## get_by_text 穿透 Shadow DOM 点击

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店达人广场的筛选标签（如"美妆护肤"）在 Shadow DOM 内部。

**坑**：用 JS evaluate 遍历 `document.querySelectorAll('span')` 找不到目标文本，因为 Shadow DOM 内的元素对外部 JS 不可见。

**解决**：用 Playwright 的 `get_by_text` + `force=True`：
```python
beauty = page.get_by_text("美妆护肤", exact=True)
await beauty.first.click(force=True, timeout=10000)
```

`get_by_text` 会自动穿透 Shadow DOM，`force=True` 跳过弹窗遮挡检查。

### 应用场景

Shadow DOM 内的文本元素交互。


## Python 脚本文件名不能叫 inspect.py

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

Python 标准库有 `inspect` 模块。如果你的脚本文件名叫 `inspect.py`，Python 的 `import inspect` 会导入你的文件而不是标准库，导致循环导入错误：

```
ImportError: cannot import name 'AbstractEventLoop' from
partially initialized module 'asyncio' (circular import)
```

**解决**：避免使用 Python 标准库模块名作为文件名（`inspect`, `test`, `email`, `json` 等）。

### 应用场景

所有 Python 脚本命名。


## GBK 编码导致终端中文乱码

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

Windows 终端默认使用 GBK 编码，Python print 输出中文时如果包含特殊字符（如 `✓`）会报 `UnicodeEncodeError`。

**坑**：`print("[ok] ✓ 选择器匹配")` 在 Windows 终端崩溃。

**解决**：
1. 不使用 emoji/特殊 Unicode 字符，用 ASCII 替代（`[ok]` 代替 `✓`）
2. 或设置环境变量 `PYTHONIOENCODING=utf-8`

### 应用场景

Windows 环境下的 Python 脚本开发。


## v-transfer-dom 不能无脑删除

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

Vue 的 `v-transfer-dom` 指令会把弹窗 DOM 移动到 body 下。删除 `.v-transfer-dom` 节点可以清除弹窗，但要注意：

**坑**：达人广场的 `content-wrapper` 内部也有一个 `.v-transfer-dom` 节点，删除它可能影响页面功能。CSS 隐藏比 DOM 删除更安全。

**解决**：优先用 CSS `display:none !important` 隐藏弹窗，DOM 删除作为最后手段。CSS 注入要做幂等检查（检查 style 标签 id 避免重复注入）。

### 应用场景

Vue 项目的弹窗自动化处理。


---

# 完整技术链路

## 项目概述

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店优选联盟达人采集自动化，用于 BD 团队批量获取达人联系方式。

**技术栈**：Python + Playwright (async) + CDP 复用浏览器 + 飞书多维表格 API

**完整流程**：
1. 通过 CDP 端口连接用户已有的 Chrome 浏览器
2. 检测登录状态（检查 biz_ticket cookie）
3. 导航到优选联盟 → 达人广场
4. 关闭所有弹窗（多策略组合）
5. 应用筛选：美妆护肤类目 + 有联系方式 + 按带货销售额降序
6. 提取列表页达人基本信息（20条/页）
7. 逐个点击"详情"（新 tab）→ 点击"联系"→ 从 popover 提取微信号/手机号
8. 关闭详情页 tab，回到列表页
9. 翻页重复
10. 写入飞书多维表格

**代码结构**：
```
scraper/
├── config.py           # CDP端口、飞书凭证、延迟参数
├── cookie_manager.py   # Cookie 保存/加载/登录检测
├── navigator.py        # SPA导航 + 筛选排序
├── extractor.py        # 列表提取 + 详情页联系方式
├── feishu_writer.py    # 飞书多维表格写入
└── main.py             # 主入口，串联全流程
```

### 应用场景

任何需要从微信小店后台批量采集数据的自动化任务。


## force=True 会导致 popover 不弹出

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店达人详情页的"联系"按钮，点击后会弹出一个 popover/tooltip 显示微信号和手机号。

**坑**：用 `click(force=True)` 点击联系按钮，Playwright 日志显示点击成功，但 popover 不弹出。用户在浏览器上也看不到点击效果。

**原因**：`force=True` 跳过了 Playwright 的 actionability 检查，直接在元素坐标上触发点击事件。但微信小店的 Vue 组件可能依赖特定的事件序列（mousedown → mouseup → click），`force=True` 可能只触发了部分事件，导致 Vue 事件处理器没有正确响应。

**解决**：不用 `force=True`，让 Playwright 执行完整的点击模拟：
```python
try:
    await btn.click(timeout=10000)  # 普通点击
except Exception:
    await btn.click(force=True)     # 回退
```

**区分场景**：
- "详情"按钮：用 `force=True` 没问题（只是触发页面跳转）
- "联系"按钮：**必须不用** `force=True`（需要触发 popover）
- 弹窗关闭按钮：用 `force=True` 没问题

### 应用场景

任何需要触发 popover/tooltip/dropdown 的按钮点击。


## 联系方式是 popover 不是 dialog

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店达人详情页点击"联系"后，联系方式以 **popover 弹出层**显示，不是 dialog/modal。

**popover 结构**：
```
"可通过微信或电话联系带货者"
微信图标 + 微信号 + 复制按钮
电话图标 + 手机号 + 复制按钮
```

**坑**：最初以为是 dialog 弹窗，用 `.weui-desktop-dialog__wrp:visible` 去找，永远找不到。

**正确提取方式**：
1. 等待 popover 出现：`page.get_by_text("可通过").wait_for(state="visible")`
2. 从 `[class*='contact']:visible` 获取 popover 文本
3. 用正则提取手机号（`1[3-9]\d{9}`）和微信号（`[a-zA-Z0-9_-]{4,20}`）

**注意**：有些达人只有手机号没有微信号，这是正常的。

### 应用场景

微信小店达人联系方式采集。


## 联系方式查看有每日配额限制

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店对联系方式查看有**账号级别的每日配额限制**。

**现象**：连续查看约 20-30 个达人联系方式后，所有达人详情页的"联系"按钮变为灰色禁用状态（CSS class 加上 `weui-desktop-btn_disabled`）。刷新页面、翻页、甚至换不同达人都无效。

**关键发现**：
- 不是 Playwright 被检测（`navigator.webdriver=false`，用的是用户自己的 Chrome）
- 不是单个达人的限制，是账号级别的全局限制
- HTML `disabled` 属性为 false，但 CSS class 包含 `_disabled`
- 可能需要等几小时或第二天才恢复

**应对策略**：
1. 正式采集时一次性运行，避免反复测试消耗配额
2. 开发调试时用 `--no-contact` 跳过联系方式提取
3. 增加操作间延迟（详情页加载后等 3-8 秒，点击联系前滚动+等待）
4. 考虑分多天采集，每天控制数量

### 应用场景

任何有频率限制的平台数据采集。


## 点击"详情"会打开新 Tab

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店达人广场列表页，点击"详情"按钮会在**新 tab** 中打开达人详情页，不是页内导航。

**坑**：最初以为是页内跳转，用 `page.wait_for_url()` 等待 URL 变化，永远等不到。

**解决**：用 `page.context.expect_page()` 捕获新 tab：
```python
async with page.context.expect_page(timeout=15000) as new_page:
    await detail_btn.first.click(force=True)
detail_page = await new_page.value
await detail_page.wait_for_load_state("domcontentloaded")
# ... 在 detail_page 上操作 ...
await detail_page.close()  # 操作完关闭，回到列表页
```

**注意**：列表页的 `page` 对象始终有效，关闭详情页 tab 后可以继续在列表页操作。

### 应用场景

任何"点击打开新 tab"的页面自动化。


## 筛选面板选择器

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

微信小店达人广场的筛选面板结构：

**类目筛选**（如"美妆护肤"）：
```python
page.locator(".weui-desktop-form__check-content"
    ).get_by_text("美妆护肤", exact=True)
```

**其他筛选**（如"有联系方式"）：
```python
page.locator(".weui-desktop-form__check-content"
    ).get_by_text("有联系方式", exact=True)
```

**排序**（如"带货销售额"降序）：
```python
th = page.locator("th").get_by_text("带货销售额")
await th.first.click()  # 第1次：升序
await th.first.click()  # 第2次：降序
```

### 应用场景

微信小店达人广场筛选操作。


---

# 下次做同类任务的建议

## 后台 SPA 页面自动化的通用方法论

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

**第一步：确认技术架构**
1. 检查是否有 Shadow DOM（`micro-app`、Web Components）
2. 如果有 Shadow DOM → 全程用 Playwright locator，禁用 JS evaluate
3. 检查 `navigator.webdriver` 是否被标记

**第二步：先手动走一遍流程**
1. 让用户在自己的浏览器上手动操作一遍完整流程
2. 每一步截图，记录 URL 变化、弹窗出现、新 tab 打开等行为
3. 特别注意：点击后是页内变化、弹窗、popover 还是新 tab

**第三步：分模块开发，逐步验证**
1. 先做登录 + 导航（`--no-contact` 模式）
2. 再做列表提取
3. 最后做详情页交互（联系方式等敏感操作）
4. 每个模块独立测试，避免一次性消耗平台配额

**第四步：反爬对策**
1. 用 CDP 连接用户已有浏览器，不要启动新实例
2. 操作间加随机延迟（1.5-4秒）
3. 敏感操作（查看联系方式）前加更长延迟
4. 首次测试用最小数量验证，确认成功后再批量运行
5. 了解平台的频率限制，分批分天采集

**第五步：数据写入**
1. 先 `--skip-feishu` 验证采集数据正确性
2. 飞书 API 支持 batch_create 和 batch_update
3. 采集失败的记录可以后续单独补充更新

### 应用场景

任何后台管理系统的数据采集自动化项目。
