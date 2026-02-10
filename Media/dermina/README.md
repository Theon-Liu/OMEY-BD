# 鸥美达播 BD 达人采集工具

微信小店优选联盟达人广场的自动化采集工具，通过 CDP 复用用户 Chrome 浏览器，采集达人信息及联系方式，写入飞书多维表格。

## 功能

- 通过 CDP 连接用户已有 Chrome（脚本退出后浏览器不关闭）
- 自动登录检测（Cookie 失效时等待扫码）
- 导航到优选联盟达人广场，自动关闭弹窗
- 筛选：美妆护肤类目 + 有联系方式 + 按带货销售额降序
- 逐页采集达人基本信息（名称、粉丝数、各渠道销售额、评分）
- 进入详情页点击"联系"按钮，从 popover 提取微信号/手机号
- 批量写入飞书多维表格（支持 batch_create 和 batch_update）

## 环境要求

- Python 3.10+
- Playwright (`pip install playwright && playwright install chromium`)
- Chrome 浏览器（以 `--remote-debugging-port=9222` 启动）

## 安装

```bash
# 1. 安装 Python 依赖
pip install -r requirements.txt

# 2. 安装 Playwright 浏览器（仅首次）
playwright install chromium
```

## 运行

```bash
# 基本运行（采集 5 页，写入飞书）
python -m scraper

# 自定义页数
python -m scraper --pages 10

# 跳过飞书写入（仅在终端输出结果）
python -m scraper --skip-feishu

# 跳过联系方式采集（只采集列表页基本信息，速度快）
python -m scraper --no-contact

# 限制每页联系方式提取数量（避免触发频率限制）
python -m scraper --max-contact 10

# 组合使用
python -m scraper --pages 3 --skip-feishu --max-contact 5
```

## 首次使用流程

1. 启动 Chrome：`chrome --remote-debugging-port=9222`
2. 运行 `python -m scraper --skip-feishu --pages=1 --no-contact` 测试登录
3. 浏览器会打开微信小店登录页，用微信扫码登录（限时 360 秒）
4. 登录成功后 Cookie 自动保存，后续运行自动加载
5. Cookie 是 session cookie，关闭 Chrome 后失效需重新扫码

## 飞书配置

采集结果写入飞书多维表格，凭证在 `scraper/config.py` 中配置：

```python
FEISHU_APP_ID = "你的飞书应用 app_id"
FEISHU_APP_SECRET = "你的飞书应用 app_secret"
FEISHU_APP_TOKEN = "多维表格的 app_token（从 URL 获取）"
FEISHU_TABLE_ID = "数据表的 table_id"
```

飞书多维表格字段：
达人名称、微信号、手机号、带货销售额、粉丝数、类目、采集时间、来源、
直播销售额、短视频销售额、公众号销售额、评分、客单价、场均成交额、
场均观看人数、粉丝性别、粉丝年龄、粉丝城市

## 项目结构

```
dermina/
├── scraper/
│   ├── __init__.py          # 包初始化
│   ├── __main__.py          # 模块入口（python -m scraper）
│   ├── main.py              # 主流程：登录→导航→采集→写入
│   ├── config.py            # 配置常量（URL、超时、飞书凭证）
│   ├── cookie_manager.py    # Cookie 保存/加载/登录检测
│   ├── navigator.py         # SPA 导航、弹窗关闭、类目筛选
│   ├── extractor.py         # 达人信息提取、翻页、联系方式
│   └── feishu_writer.py     # 飞书多维表格批量写入
├── data/                    # 运行时数据（自动创建，已 gitignore）
│   ├── cookies.json         # 登录 Cookie
│   └── debug_*.png          # 调试截图
├── requirements.txt         # Python 依赖
└── README.md                # 本文件
```

## 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--pages N` | 采集页数 | 5 |
| `--skip-feishu` | 跳过飞书写入 | 关闭 |
| `--no-contact` | 跳过联系方式采集 | 关闭 |
| `--max-contact N` | 每页最多提取联系方式数量 | 0（全部） |
| `--headless` | 无头模式 | 关闭 |

## 注意事项

- 联系方式查看有**每日配额限制**，连续查看 20-30 个后会全部禁用，需等待恢复
- 正式采集建议一次性运行，避免反复测试消耗配额
- 开发调试用 `--no-contact` 或 `--max-contact 3` 减少配额消耗
- Cookie 是 session cookie，关闭 Chrome 后失效
- 脚本通过 CDP 连接浏览器，退出后浏览器保持打开

---

## 友望数据采集模块 (youwang/)

独立模块，采集 [友望数据](https://www.youwant.cn) 直播带货榜达人信息，提取详情页简介原文写入飞书。

### 功能

- 通过 CDP 连接用户已有 Chrome
- 手机号+密码自动登录（Cookie 持久化）
- 导航到直播带货榜，自动切换月榜
- 提取榜单达人基本信息（排名、销售额、粉丝数等）
- 进入详情页提取简介原文（含非标准格式联系方式）
- 批量写入飞书多维表格（15 字段）

### 运行

```bash
# 调试（不提取简介、不写飞书）
python -m youwang --skip-feishu --pages=1 --no-contact

# 测试简介提取（不写飞书）
python -m youwang --skip-feishu --pages=1

# 正式采集（含简介 + 飞书写入）
python -m youwang --pages=5
```

### 项目结构

```
youwang/
├── __init__.py          # 包初始化
├── __main__.py          # 模块入口（python -m youwang）
├── main.py              # 主流程：登录→导航→采集→写入
├── config.py            # 配置常量（URL、账号、飞书凭证）
├── cookie_manager.py    # Cookie 管理 + 手机号密码自动登录
├── navigator.py         # 导航到直播带货榜 + 月榜切换
├── extractor.py         # 榜单列表提取 + 详情页简介原文
└── feishu_writer.py     # 飞书多维表格批量写入
```

### 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--pages N` | 采集页数 | 5 |
| `--skip-feishu` | 跳过飞书写入 | 关闭 |
| `--no-contact` | 跳过详情页简介提取 | 关闭 |
| `--max-contact N` | 每页最多提取简介数量 | 0（全部） |
| `--headless` | 无头模式 | 关闭 |
