# 友望数据达人采集 Scraper 踩坑记录

## 友望有两套页面系统：外部营销页 vs 内部 SPA

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

友望数据（youwant.cn）有两套完全不同的页面系统：

1. **外部营销页**：`/rank/LiveSale` → 重定向到 `/rank/livesale/1/20240821/0.html`
   - 只有表头，没有实际数据（需要会员才能看）
   - 标准 HTML 表格结构
   - URL 参数翻页

2. **内部 SPA 页**：`/home/#/liveSearch/saleRank`
   - 有完整数据（10条/页）
   - Vue + Element UI 组件
   - 使用 `div.list-row` + `div.col-cell` 自定义布局（不是 HTML table）
   - Hash 路由（`#/`）

**坑**：最初按外部页面的 URL 和 DOM 结构写选择器，全部匹配 0 行。

**解决**：通过页面上的"查看更多榜单数据>"链接发现了内部 SPA 页面的真实 URL。

### 应用场景

SaaS 平台通常有公开展示页和登录后内部页，DOM 结构完全不同，必须确认目标页面。


## 登录检测不能用 CSS class，要用页面文本关键词

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

友望的登录检测经历了多次失败：

**失败方案1**：用 `[class*='login']:visible` 查找登录按钮
- 问题：匹配到了非登录相关的元素（class 中碰巧包含 login 字样）

**失败方案2**：在营销首页（`www.youwant.cn`）检测登录状态
- 问题：营销首页不显示"工作台"等已登录标志，即使已登录也检测不到

**成功方案**：导航到内部页面（`/home/#/search/blogger`），检测页面文本：
```python
logged_in_keywords = ["工作台", "购买续费", "我的订阅", "数据导出管理"]
text = await page.inner_text("body")
for kw in logged_in_keywords:
    if kw in text:
        return True
```

**经验**：
1. CSS class 选择器容易误匹配，文本关键词更可靠
2. 登录检测必须在正确的页面上进行（内部页面 vs 营销首页）
3. 不同页面显示的已登录标志不同

### 应用场景

任何 SPA 平台的登录状态检测。


## Element UI 组件选择器不能想当然

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

友望使用 Element UI，但组件用法不一定符合预期：

**坑1：日榜/月榜不是 el-tabs**
- 预期：日榜/周榜/月榜是 `el-tabs` 组件（`.el-tabs__item`）
- 实际：是 `el-button-group` 内的按钮组
- 激活状态：`el-button--primary`（不是 `is-active`）

**坑2：数据行不是 HTML table**
- 预期：榜单数据在 `<table><tbody><tr>` 中
- 实际：用 `div.list-row` + `div.col-cell` 自定义布局
- 列顺序：排名|主播信息|带货直播|观众总数|场均观看|预估销量|预估销售额|操作

**经验**：必须先用诊断脚本探测实际 DOM 结构，不能根据视觉外观猜测组件类型。

```python
# 诊断脚本模板
tabs = page.locator('.el-tabs__item')
print(f'el-tabs: {await tabs.count()}')
buttons = page.locator('.el-button-group button')
print(f'button-group: {await buttons.count()}')
for i in range(await buttons.count()):
    text = await buttons.nth(i).inner_text()
    cls = await buttons.nth(i).get_attribute('class')
    print(f'  [{i}] {text} | {cls}')
```

### 应用场景

任何使用 Element UI / Ant Design / Vuetify 等组件库的页面自动化。


## 商务合作微信号在简介文本中，不在独立字段

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

友望达人详情页的联系方式提取方式与微信小店不同：

**微信小店**：点击"联系"按钮 → popover 弹出 → 独立字段显示微信号/手机号
**友望数据**：联系方式嵌在达人简介文本中，格式为 `商务合作:xxx`

**示例**：
```
简介：品质良心价实在 美食安心有依赖 肥肥近期视频看这里@欧品美货 商务合作:cczzhh128
```

**正则提取**：
```python
wx_patterns = [
    r"商务合作[：:\s]*([a-zA-Z0-9_-]{4,30})",
    r"(?:商务微信|微信号?)[：:\s]+([a-zA-Z0-9_-]{4,30})",
    r"(?:WeChat|wechat|wx)[：:\s]+([a-zA-Z0-9_-]{4,30})",
]
```

**注意**：不是所有达人都有商务合作微信号，央视网非遗等官方账号通常没有。

### 应用场景

从非结构化文本中提取联系方式。


## 多 Tab 累积导致 ERR_INSUFFICIENT_RESOURCES

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

通过 CDP 复用浏览器时，每次运行脚本如果不清理之前打开的 tab，tab 会不断累积。

**现象**：运行几次后浏览器报 `ERR_INSUFFICIENT_RESOURCES`，页面无法加载。

**解决**：在脚本启动时关闭多余 tab，只保留一个：
```python
pages = context.pages
if len(pages) > 1:
    for extra in pages[1:]:
        try:
            await extra.close()
        except Exception:
            pass
    pages = context.pages
page = pages[0] if pages else await context.new_page()
```

### 应用场景

CDP 复用浏览器的长期运行脚本。


## BD 文档分析：友望采集流程要点

- **来源**：鸥美达播BD业务流程文档
- **日期**：2026-02-10
- **置信度**：高

### 内容

BD 团队使用友望数据的完整流程（4步29个子步骤）：

**步骤一（可自动化）**：获取联系方式
1. 进入友望首页 → 点击"直播带货榜"
2. 点击**月榜**（关键！默认是日榜）
3. 点击达人行的"详情"进入详情页
4. 在详情页找到"商务合作"微信号
5. 复制微信号

**步骤二~四（手动操作）**：
- 步骤二：在企业微信中添加达人为好友，拉群
- 步骤三：群发达播资料包（文字+Excel）
- 步骤四：AI Agent 在群内自动回复客户问题

**关键发现**：
- 必须切换到**月榜**，不是默认的日榜
- 不需要美妆类目筛选（与微信小店 scraper 不同）
- 联系方式在详情页简介中，不是弹窗

### 应用场景

友望数据采集功能开发的需求参考。


---

# 跨平台 Scraper 对比经验

## 微信小店 vs 友望数据：架构差异总结

- **来源**：自己
- **日期**：2026-02-10
- **置信度**：高

### 内容

| 维度 | 微信小店 | 友望数据 |
|------|---------|---------|
| 登录方式 | 微信扫码（无法自动化） | 手机号+密码（可自动填写） |
| 页面架构 | micro-app Shadow DOM | Vue + Element UI SPA |
| 数据容器 | HTML `<table>` | `div.list-row` + `div.col-cell` |
| 联系方式 | popover 弹出独立字段 | 简介文本中正则提取 |
| 筛选方式 | 类目标签 + 排序 | 按钮组切换（日/周/月榜） |
| 频率限制 | 联系方式每日约20-30次 | 待确认 |
| 翻页 | 点击分页按钮 | el-pagination 组件 |
| 详情页 | 新 tab 打开 | 新 tab 打开（相同） |

**通用模式**：
- CDP 复用浏览器 ✅
- Cookie 持久化 ✅
- 飞书多维表格写入 ✅
- 分模块开发（config/cookie/nav/extract/feishu） ✅

**差异化处理**：
- 登录检测逻辑完全不同
- 选择器完全不同
- 联系方式提取策略不同

### 应用场景

新增第三个平台 scraper 时的架构参考。
