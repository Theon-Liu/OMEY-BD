## OpenClaw 生态系统架构与设计经验

- **来源**：自己（半个月实践搭建）
- **日期**：2026-02-09 ~ 2026-02-26
- **领域**：技术/AI Agent 平台架构
- **置信度**：高

### 内容

#### 1. 多 Agent 架构

Mac Mini 上运行 4 个 Agent，三级权限隔离：

| Agent | 模型 | 权限 | 用途 |
|-------|------|------|------|
| Matrix（主）🔮 | claude-opus-4-6 | admin | 全能主 Agent，飞书对接 TheOne |
| xinye | claude-opus-4-6 | admin | 美股生物医药分析（财富密码系统） |
| qianhong | claude-sonnet-4-5-20250514 | trusted | 飞书对接 XinYeWang |
| yanxu | claude-sonnet-4-5-20250514 | basic | 飞书对接其他用户 |

权限层级：admin（全部能力）> trusted（无 shell/安全技能）> basic（仅对话+搜索）

跨 Agent 通信：通过各自 workspace 下的 `INBOX.md` 文件，写入消息后对方下次启动时读取。

#### 2. 搜索能力矩阵

统一入口 `scripts/search_matrix.py`，7 个搜索引擎分轻/重两级策略：

**轻量搜索**（日常问答）：内置 web_search → 不够再加 Brave/SerpAPI
**重度搜索**（深度调研）：并行发起 3+ 引擎，交叉验证

| 引擎 | 场景 | 特点 |
|------|------|------|
| web_search | 内置默认 | 免费，英文好 |
| Brave Search | 英文深度搜索 | 付费，需代理 |
| SerpAPI | 中文搜索、site 限定 | 付费，必须直连 |
| Tavily | 备选 | 付费，需代理 |
| Firecrawl | SPA 页面抓取 | 付费，云端渲染 |
| GitHub | 技术调研 | gh CLI |
| WeChat/Sogou | 微信公众号 | 搜狗微信搜索 |

经验：搜索中文内容 WebSearch 基本无用，必须走 SerpAPI 百度/Google 中文。

#### 3. 云端 ECS 部署（本地-云端混合架构）

阿里云 ECS（106.14.38.162）部署 5 个云端 Agent：main/searcher/collector/monitor/mailer

本地 ↔ 云端通信：SSH 隧道（本地 18790 → 云端 18789）
用途：云端 Agent 处理不需要代理的任务（国内 API 调用、邮件发送等），本地处理需要代理的任务

#### 4. 自动化体系（9 个 Cron 任务）

| 任务 | 频率 | 功能 |
|------|------|------|
| 超级助理系统 | 每日 7:15 | 晨间汇报、日程提醒 |
| AI 进化系统 | 每日 7:00 | 8 维度自评打分（满分 160，当前 124 S级） |
| 记忆整理 | 每日 23:00 | 清理过期记忆、归档 |
| 自愈巡检 | 每 30 分钟 | 检查 gateway/agent 健康状态，自动重启 |
| 每日 Git 推送 | 每日 1:00 | workspace 变更自动 push 到 GitHub |
| 美股财富密码 | 每日 16:00 (LA) | xinye agent 执行美股生物医药分析 |
| 小红书 session 保活 | 每周三 10:00 | 防止 xhs_tool.py 的 cookie 过期 |
| API/Cookie 巡检 | 周一/四 9:00 | 检查各平台 API 和 Cookie 有效性 |
| 每周社区学习 | 周一 10:00 | 学习 OpenClaw 社区新功能 |

经验：代理断了 → 所有 cron 级联超时，自愈系统也救不了（因为自愈本身也要调 API）。这是单点故障。

#### 5. 飞书深度集成

- WebSocket 长连接，4 个 Agent 绑定不同飞书用户（通过 peer ID 匹配）
- 130 项飞书权限（几乎全开）
- 支持：文本消息、图片发送/接收、富文本、交互卡片
- Session 管理：每个对话独立 session，transcript 过大时自动压缩（否则 400 错误）
- 图片处理：飞书图片需先通过 API 下载再传给模型，不能直接用 URL

#### 6. 安全套件（clawsec）

4 个安全技能：仅 admin 权限 Agent 可用，用于系统级操作（进程管理、文件权限、网络诊断等）

#### 7. 浏览器自动化

- 截图工具：动态分辨率策略（根据目标元素大小调整）
- cliclick：macOS 原生鼠标/键盘模拟（用于无法通过 DOM 操作的场景）
- 雪球登录：WAF 绕过方案（xinye agent 用于获取美股数据）

#### 8. Claude Code ↔ Matrix 双向协作

- `open-claw/for-claude/` 目录：Matrix 写入信息供 Claude Code 读取
- GitHub 做中转：Matrix 每日 push，Claude Code 可 pull 获取最新状态
- 互补关系：Claude Code 擅长代码开发，Matrix 擅长 24/7 自动化运行

### 应用场景

- 搭建多 Agent AI 平台的架构参考
- 本地-云端混合部署的设计模式
- AI Agent 自动化运维体系的最佳实践
- 飞书/企业 IM 深度集成的经验

### 相关

- [[tech/openclaw-ops]] — 运维踩坑经验（故障排查）
- [[tech/wecom-automation]] — 企业微信自动化（类似的 IM 集成经验）
- 人物：TheOne（系统所有者和架构师）
- 项目：OpenClaw/Matrix
