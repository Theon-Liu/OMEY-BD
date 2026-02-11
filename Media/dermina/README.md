# 鸥美达播 BD 达人采集工具

微信小店优选联盟达人广场 + 友望数据平台的自动化采集工具。
通过 CDP 复用用户 Chrome 浏览器，采集达人信息及联系方式，写入飞书多维表格。

## 快速开始（exe 版本）

非技术人员直接使用打包好的 exe，无需安装 Python。

1. 将 `scraper_wxstore/exe/` 整个文件夹复制到目标电脑
2. 编辑 `config.yaml` 填写飞书凭证
3. 双击 `scraper_wxstore.exe` 运行
4. 首次运行需微信扫码登录，后续自动加载 Cookie
5. 程序结束后按回车键退出

## 配置文件 (config.yaml)

所有配置通过 `config.yaml` 管理，修改后直接生效：

```yaml
feishu:
  app_id: "飞书应用 ID"
  app_secret: "飞书应用密钥"
  app_token: "多维表格 token"
  table_id: "数据表 ID"

scrape:
  target: 20              # 每次采集新达人数量
  max_pages: 5            # 最多翻几页
  use_feishu: true        # true=写入飞书，false=仅终端打印
  extract_contact: true   # true=提取微信号/手机号
  extract_detail: true    # true=打开详情页提取客单价等

browser:
  show_browser: true      # true=显示浏览器窗口
  chrome_path: ""         # Chrome 路径，留空自动查找
```

## 开发模式运行

```bash
# 安装依赖
pip install -r requirements.txt
playwright install chromium

# 调试（不写飞书、不提取联系方式）
python -m scraper_wxstore --no-feishu --pages=1 --no-contact

# 小批量测试
python -m scraper_wxstore --target=10 --pages=2

# 正式采集
python -m scraper_wxstore --pages=5
```

## scraper_wxstore 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--target N` | 目标采集新达人数量 | 20 |
| `--pages N` | 最大翻页数 | 5 |
| `--no-feishu` | 不写飞书，仅终端打印 | 关闭 |
| `--no-contact` | 不提取联系方式 | 关闭 |

CLI 参数只能关闭功能（覆盖 config.yaml），开启功能在 config.yaml 中设置。

## 项目结构

```
dermina/
├── scraper_wxstore/            # 微信小店达人广场采集
│   ├── config.py               # 从 config.yaml 加载配置
│   ├── config.yaml             # 用户配置文件
│   ├── cookie_manager.py       # Cookie 保存/加载/登录检测
│   ├── navigator.py            # SPA 导航、弹窗关闭、类目筛选
│   ├── extractor.py            # 达人信息提取、翻页、联系方式
│   └── feishu_writer.py        # 飞书多维表格批量写入
├── scraper_youwang/            # 友望数据平台采集（独立模块）
├── build_scraper.py            # scraper_wxstore exe 打包入口
├── scraper.spec                # scraper_wxstore PyInstaller 配置
├── build_scraper.bat           # scraper_wxstore 一键构建
├── data/                       # 运行时数据（Cookie、截图）
└── requirements.txt            # Python 依赖
```

## 注意事项

- 联系方式查看有每日配额限制，连续查看 20-30 个后会全部禁用
- 正式采集建议一次性运行，开发调试用 `--no-contact`
- Cookie 是 session cookie，关闭 Chrome 后失效需重新扫码
- 脚本通过 CDP 连接浏览器，退出后浏览器保持打开
- 采集前自动读取飞书已有达人进行去重

## exe 打包

使用 PyInstaller onedir 模式（Playwright driver 含 node.exe ~86MB）。

```bash
build_scraper.bat   # 输出到 scraper_wxstore/exe/，约 135MB
```

---

## 友望数据采集模块 (scraper_youwang/)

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
python -m scraper_youwang --skip-feishu --pages=1 --no-contact

# 正式采集（含简介 + 飞书写入）
python -m scraper_youwang --pages=5

# exe 模式
scraper_youwang\exe\scraper_youwang.exe
```

### 项目结构

```
scraper_youwang/
├── config.py           # 从 config.yaml 加载配置
├── config.yaml         # 用户配置文件（友望账号、飞书凭证）
├── cookie_manager.py   # Cookie 管理 + 手机号密码自动登录
├── navigator.py        # 导航到直播带货榜 + 月榜切换
├── extractor.py        # 榜单列表提取 + 详情页简介原文
└── feishu_writer.py    # 飞书多维表格批量写入
```

### 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--pages N` | 采集页数 | 5 |
| `--skip-feishu` | 跳过飞书写入 | 关闭 |
| `--no-contact` | 跳过详情页简介提取 | 关闭 |
| `--max-contact N` | 每页最多提取简介数量 | 0（全部） |
| `--headless` | 无头模式 | 关闭 |
