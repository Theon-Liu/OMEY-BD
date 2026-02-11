# dermina — BD 达人采集工具集

为欧美药妆 BD 团队提供达人自动化采集工具，支持微信小店和友望数据两个平台。
通过 CDP 复用用户 Chrome，采集达人信息及联系方式，写入飞书多维表格。

## 快速开始（exe 版本）

非技术人员直接使用打包好的 exe，无需安装 Python。

### 微信小店采集

1. 将 `scraper_wxstore/exe/` 整个文件夹复制到目标电脑
2. 编辑 `config.yaml` 填写飞书凭证
3. 双击 `scraper_wxstore.exe` 运行
4. 首次运行需微信扫码登录，后续自动加载 Cookie
5. 程序结束后按回车键退出

### 友望数据采集

1. 将 `scraper_youwang/exe/` 整个文件夹复制到目标电脑
2. 编辑 `config.yaml` 填写友望账号和飞书凭证
3. 双击 `scraper_youwang.exe` 运行
4. 首次运行自动登录（手机号+密码），后续加载 Cookie
5. 程序结束后按回车键退出

## 配置文件 (config.yaml)

两个模块各自有独立的 config.yaml，格式类似：

```yaml
scrape:
  target: 20              # 每次采集新达人数量
  use_feishu: true        # true=写入飞书，false=仅终端打印
  extract_contact: true   # true=提取联系方式/简介

browser:
  show_browser: true      # true=显示浏览器窗口
  chrome_path: ""         # Chrome 路径，留空自动查找
```

## 开发模式运行

```bash
pip install -r requirements.txt
playwright install chromium

# 微信小店
python -m scraper_wxstore --no-feishu --pages=1 --no-contact  # 调试
python -m scraper_wxstore --pages=5                            # 正式采集

# 友望数据
python -m scraper_youwang --no-feishu --pages=1 --no-contact  # 调试
python -m scraper_youwang --pages=5                            # 正式采集
```

## 命令行参数

两个模块参数格式一致：

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--target N` | 目标采集新达人数量 | 20 |
| `--pages N` | 最大翻页数 | 5 |
| `--no-feishu` | 不写飞书，仅终端打印 | 关闭 |
| `--no-contact` | 不提取联系方式/简介 | 关闭 |
| `--max-contact N` | 每页最多提取联系方式数量，0=全部 | 0 |

CLI 参数只能关闭功能（覆盖 config.yaml），开启功能在 config.yaml 中设置。

## 项目结构

```
dermina/
├── scraper_wxstore/            # 微信小店达人广场采集
│   ├── config.py / config.yaml
│   ├── cookie_manager.py       # Cookie + 微信扫码登录
│   ├── navigator.py            # SPA 导航、弹窗关闭、类目筛选
│   ├── extractor.py            # 达人信息提取、翻页、联系方式
│   ├── feishu_writer.py        # 飞书写入（18字段）
│   ├── build/                  # 打包配置
│   └── exe/                    # 打包输出
├── scraper_youwang/            # 友望数据直播带货榜采集
│   ├── config.py / config.yaml
│   ├── cookie_manager.py       # Cookie + 手机号密码登录
│   ├── navigator.py            # 导航到直播带货榜、月榜切换
│   ├── extractor.py            # 榜单提取、详情页简介
│   ├── feishu_writer.py        # 飞书写入（15字段）
│   ├── build/                  # 打包配置
│   └── exe/                    # 打包输出
├── build_scraper.bat           # wxstore 一键构建
├── data/                       # 运行时数据（Cookie）
└── requirements.txt
```

## 注意事项

- 联系方式查看有每日配额限制，开发调试用 `--no-contact`
- 采集前自动读取飞书已有达人进行去重
- 脚本通过 CDP 连接浏览器，退出后浏览器保持打开
- exe 约 135MB（含 Playwright driver + node.exe）

## exe 打包

```bash
scraper_wxstore/build/build.bat    # wxstore → scraper_wxstore/exe/
scraper_youwang/build/build.bat    # youwang → scraper_youwang/exe/
```
