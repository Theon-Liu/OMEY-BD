# dermina — BD 达人采集工具集

## 项目概述

为 XiaoXiaoHu（欧美药妆 CEO）的 BD 团队提供达人自动化采集工具。
包含两个独立采集模块，分别对接不同数据源，采集结果写入各自的飞书多维表格。

| 模块 | 数据源 | 登录方式 | 飞书表格 |
|------|--------|----------|----------|
| scraper_wxstore | 微信小店优选联盟达人广场 | 微信扫码 | `Q5Uhbc3HWaM2WRsnHofcYJ2Pnlb` |
| scraper_youwang | 友望数据直播带货榜 | 手机号+密码 | `VgFVbKTQ1aIxsHsZTLNclydAnGg` |

## 共同技术栈

- Playwright (Python async) + CDP 复用用户 Chrome（端口 9222）
- 飞书多维表格 API 写入（应用 `cli_a903d3c1d0719bc2`，凭证在全局 rules/api-credentials.md）
- PyInstaller onedir 打包为 exe（含 Playwright driver + node.exe，~135MB）
- config.yaml 统一配置（正向语义：use_feishu/extract_contact/show_browser，true=启用）
- 飞书去重：采集前读取已有达人名称，跳过重复
- 目标数量驱动：采集到 N 条新达人或翻完页数自动停止

## 项目根目录

```
dermina/
├── scraper_wxstore/     # 微信小店采集模块
├── scraper_youwang/     # 友望数据采集模块
├── data/                # 运行时数据（Cookie 等）
├── requirements.txt
└── TODO-v2.md
```

---

## scraper_wxstore — 微信小店达人采集

### 代码结构

```
scraper_wxstore/
├── config.py           # 从 config.yaml 加载配置（frozen-aware 路径）
├── config.yaml         # 配置文件（飞书凭证、采集参数、浏览器设置）
├── cookie_manager.py   # Cookie 保存/加载/登录检测
├── navigator.py        # SPA导航 + 弹窗关闭 + 筛选排序
├── extractor.py        # 列表提取 + 详情页 + 联系方式(popover) + 翻页
├── feishu_writer.py    # 飞书多维表格写入（18字段，含去重）
├── main.py             # 主入口，Chrome查找 + CDP连接 + 采集流程
├── build/              # 打包配置（build.bat + scraper_wxstore.spec + build_entry.py）
└── exe/                # 打包输出（scraper_wxstore.exe + config.yaml）
```

### 关键技术约束

- **Shadow DOM**：页面在 `<micro-app shadowdom="true">` 中，必须用 Playwright locator（自动穿透），禁用 `page.evaluate()`
- **force=True 规则**："详情"按钮可用，"联系"按钮禁止（需触发 popover），弹窗关闭可用
- **联系方式**：popover 形式，`get_by_text("可通过")` 等待，`[class*='contact']:visible` 提取
- **每日配额**：联系方式查看约 20-30 次/天，调试用 `--no-contact`

### 飞书表格

- app_token: `Q5Uhbc3HWaM2WRsnHofcYJ2Pnlb` / table_id: `tblghRO1MA0zatgz`
- 18 字段（含评分、客单价、场均数据、粉丝画像等）

### 运行

```bash
python -m scraper_wxstore --no-feishu --pages=1 --no-contact  # 调试
python -m scraper_wxstore --target=10 --pages=2                # 小批量
python -m scraper_wxstore --pages=5                            # 正式采集
```

### 打包

```bash
scraper_wxstore/build/build.bat   # 输出到 scraper_wxstore/exe/
```

---

## scraper_youwang — 友望数据达人采集

### 代码结构

```
scraper_youwang/
├── config.py           # 从 config.yaml 加载配置（frozen-aware 路径）
├── config.yaml         # 配置文件（友望账号、飞书凭证、采集参数）
├── cookie_manager.py   # Cookie 管理 + 手机号密码自动登录
├── navigator.py        # 导航到直播带货榜 + 美妆类目筛选
├── extractor.py        # 榜单列表提取 + 详情页简介原文提取
├── feishu_writer.py    # 飞书多维表格写入（15字段）
├── main.py             # 主入口，Chrome查找 + CDP连接 + 采集流程
├── build/              # 打包配置（build.bat + youwang.spec + build_entry.py）
└── exe/                # 打包输出（scraper_youwang.exe + config.yaml）
```

### 关键技术约束

- **DOM 结构**：数据行 `div.list-row` + `div.col-cell`（非 HTML table）
- **月榜切换**：`.el-button-group button:has-text('月榜')`，检查 `el-button--primary` 确认激活
- **简介提取**：详情页 `.inner-intro`，含非标准格式联系方式（emoji + 微信号混排）
- **Windows 编码**：print 含 emoji 需 `encode("gbk", errors="replace")` 避免崩溃
- **飞书字段**：全部文本类型（type=1），采集时间为日期类型（type=5）

### 飞书表格

- app_token: `VgFVbKTQ1aIxsHsZTLNclydAnGg` / table_id: `tbly6TXUAJWaNQhN`
- 15 字段：达人名称、视频号、排名、描述、直播场次、预估销售额/销量、场均销售额/观看、观众总数、粉丝数、达人简介、采集时间、来源平台、BD状态

### 运行

```bash
python -m scraper_youwang --no-feishu --pages=1 --no-contact  # 调试
python -m scraper_youwang --no-feishu --pages=1               # 测试简介提取
python -m scraper_youwang --pages=5                            # 正式采集
```

### 打包

```bash
scraper_youwang/build/build.bat   # 输出到 scraper_youwang/exe/
```
