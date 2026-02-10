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
scraper/
├── config.py           # CDP端口、飞书凭证、延迟参数
├── cookie_manager.py   # Cookie 保存/加载/登录检测
├── navigator.py        # SPA导航 + 弹窗关闭 + 筛选排序
├── extractor.py        # 列表提取 + 详情页联系方式(popover)
├── feishu_writer.py    # 飞书多维表格写入
└── main.py             # 主入口，串联全流程
```

## 飞书多维表格

- app_token: `Q5Uhbc3HWaM2WRsnHofcYJ2Pnlb`
- table_id: `tblghRO1MA0zatgz`
- 飞书应用: `cli_a903d3c1d0719bc2`（凭证在全局 rules/api-credentials.md）

## 运行命令

```bash
python -m scraper --skip-feishu --pages=1 --no-contact  # 调试
python -m scraper --pages=1 --max-contact=5             # 小批量测试
python -m scraper --pages=5                             # 正式采集
```

## 待完成

- [ ] 详情页额外字段采集（评分、客单价、场均数据、粉丝画像）
- [ ] 飞书表格已创建对应字段，代码尚未实现提取逻辑
- [ ] 多页采集翻页功能待验证
- [ ] 清理 data/ 下的诊断脚本（diag_*.py）
