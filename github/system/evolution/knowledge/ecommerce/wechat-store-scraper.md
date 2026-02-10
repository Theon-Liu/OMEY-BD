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
