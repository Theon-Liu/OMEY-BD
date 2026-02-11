# 鸥美达播 BD 达人采集项目

## 项目概述

微信小店优选联盟达人广场自动化采集工具，为 XiaoXiaoHu（欧美药妆 CEO）的 BD 团队服务。
通过 Playwright + CDP 复用用户 Chrome，采集达人信息和联系方式，写入飞书多维表格。

## 技术架构

- **Playwright (Python async)** + CDP 连接用户 Chrome（端口 9222）
- **微信小店后台**使用 micro-app 微前端，内容在 Shadow DOM 中
- **飞书多维表格 API** 写入采集结果

## 关键技术约束

### Shadow DOM
页面内容在 `<micro-app shadowdom="true">` 中，JS `evaluate()` 无法访问。
**必须用 Playwright locator**（自动穿透 Shadow DOM），禁用 `page.evaluate()` 查找元素。

### force=True 使用规则
- "详情"按钮：可以用 `force=True`（只触发页面跳转）
- "联系"按钮：**禁止用 force=True**（需要触发 popover，force 会导致 popover 不弹出）
- 弹窗关闭按钮：可以用 `force=True`

### 联系方式提取
联系方式是 **popover**（不是 dialog/modal），点击"联系"按钮后在按钮下方弹出。
用 `get_by_text("可通过")` 等待 popover，从 `[class*='contact']:visible` 提取文本。

### 频率限制
联系方式查看有**每日账号级配额**，约 20-30 次后全部禁用。
开发调试用 `--no-contact`，正式采集一次性运行。

## 代码结构

```
scraper_wxstore/
├── config.py           # 从 config.yaml 加载配置（frozen-aware 路径）
├── config.yaml         # 用户可编辑的配置文件（飞书凭证、采集参数、浏览器设置）
├── cookie_manager.py   # Cookie 保存/加载/登录检测
├── navigator.py        # SPA导航 + 弹窗关闭 + 筛选排序
├── extractor.py        # 列表提取 + 详情页 + 联系方式(popover) + 翻页
├── feishu_writer.py    # 飞书多维表格写入（18字段，含去重）
└── main.py             # 主入口，Chrome查找 + CDP连接 + 采集流程
build_scraper.py        # PyInstaller 打包入口
scraper.spec            # PyInstaller 配置（collect_all playwright）
build_scraper.bat       # 一键构建脚本
```

## 飞书多维表格

- app_token: `Q5Uhbc3HWaM2WRsnHofcYJ2Pnlb`
- table_id: `tblghRO1MA0zatgz`
- 飞书应用: `cli_a903d3c1d0719bc2`（凭证在全局 rules/api-credentials.md）

## 配置方式

所有配置通过 `config.yaml` 管理（开发时在 scraper_wxstore/ 下，exe 打包后在 exe 同级）：
- `scrape.use_feishu: true` — 写入飞书（true=启用）
- `scrape.extract_contact: true` — 提取联系方式（true=启用）
- `scrape.extract_detail: true` — 打开详情页提取客单价等
- `browser.show_browser: true` — 显示浏览器窗口（true=显示）
- `browser.chrome_path: ""` — Chrome 路径，留空自动查找

## 运行命令

```bash
# 开发模式
python -m scraper_wxstore --no-feishu --pages=1 --no-contact  # 调试
python -m scraper_wxstore --target=10 --pages=2                # 小批量
python -m scraper_wxstore --pages=5                            # 正式采集

# exe 模式（双击运行，配置通过 config.yaml）
scraper_wxstore\exe\scraper_wxstore.exe
```

## exe 打包

PyInstaller onedir 模式（Playwright driver 含 node.exe ~86MB，onefile 每次启动要解压太慢）。

```bash
build_scraper.bat   # 一键构建，输出到 scraper_wxstore/exe/
```

交付物：
```
scraper_wxstore/exe/
├── scraper_wxstore.exe  # 主程序（双击运行）
├── config.yaml          # 用户编辑的配置
├── data/                # 运行时数据（Cookie 等）
└── _internal/           # PyInstaller 运行时（不用管）
```

## 已完成

- [x] 全字段采集（18字段：评分、客单价、场均数据、粉丝画像等）
- [x] 飞书去重（采集前读取已有达人，跳过重复）
- [x] 多页自动翻页（凑够目标数量或翻完自动停止）
- [x] exe 打包（PyInstaller onedir，含 Playwright driver）
- [x] 配置正向语义化（use_feishu/extract_contact/show_browser，true=启用）
- [x] 程序结束等待用户确认退出

## 待完成

- [ ] 清理 data/ 下的诊断脚本（diag_*.py）

## 友望数据采集模块 (scraper_youwang/)

独立模块，采集友望数据平台（youwant.cn）直播带货榜达人信息。

### 与 scraper_wxstore 的差异
- 登录方式：手机号+密码（可自动填写），非微信扫码
- 数据来源：直播带货榜（非达人广场）
- 联系方式：详情页 `.inner-intro` 简介原文（非标准格式，存原文后续在飞书提取）
- 翻页：el-pagination 分页组件

### 关键技术约束

- **DOM 结构**：数据行 `div.list-row` + `div.col-cell`（非 HTML table）
- **月榜切换**：`.el-button-group button:has-text('月榜')`，检查 `el-button--primary` 确认激活
- **简介提取**：详情页 `.inner-intro` 元素，含非标准格式联系方式（emoji + 微信号混排）
- **Windows 编码**：print 含 emoji 文本需 `encode("gbk", errors="replace")` 避免崩溃
- **飞书字段类型**：全部为文本类型（type=1），采集时间为日期类型（type=5）

### 代码结构

```
scraper_youwang/
├── config.py           # 从 config.yaml 加载配置（frozen-aware 路径）
├── config.yaml         # 用户可编辑的配置文件
├── cookie_manager.py   # Cookie 管理 + 手机号密码自动登录
├── navigator.py        # 导航到直播带货榜 + 美妆类目筛选
├── extractor.py        # 榜单列表提取 + 详情页简介原文提取
├── feishu_writer.py    # 飞书写入（15字段映射，含达人简介）
└── main.py             # 主入口，Chrome查找 + CDP连接 + 采集流程
build_entry.py          # PyInstaller 打包入口（scraper_youwang/build/ 下）
youwang.spec            # PyInstaller 配置
build.bat               # 一键构建脚本
```

### 飞书多维表格
- app_token: `VgFVbKTQ1aIxsHsZTLNclydAnGg`
- table_id: `tbly6TXUAJWaNQhN`
- 15 字段：达人名称、视频号、排名、直播场次、预估销售额、预估销量、场均销售额、场均观看人次、粉丝数、达人简介、采集时间、来源平台、BD状态

### 运行命令

```bash
python -m scraper_youwang --skip-feishu --pages=1 --no-contact  # 调试（不提取简介、不写飞书）
python -m scraper_youwang --skip-feishu --pages=1               # 测试简介提取
python -m scraper_youwang --pages=5                              # 正式采集（含简介+飞书写入）
```

### 已完成

- [x] 登录流程（手机号+密码自动填写）
- [x] 月榜切换（el-button-group）
- [x] 列表数据提取（10条/页）
- [x] 详情页简介原文提取
- [x] 飞书多维表格写入（15字段）
- [x] Windows gbk 编码兼容（emoji 安全输出）

### 待完成

- [ ] 多页采集翻页功能验证
- [ ] 飞书中从简介提取联系方式（后处理）
