## OpenClaw 运维踩坑经验

- **来源**：自己（实际事故排查）
- **日期**：2026-02-26
- **领域**：技术/AI Agent 运维
- **置信度**：高

### 内容

#### 1. npm 升级风险
- openclaw 通过 npm 全局安装（`npm install -g openclaw`），升级时如果中断会留下带随机后缀的临时文件（如 `.openclaw-XN4sJgIH`），导致命令消失
- 修复：`rm -rf /opt/homebrew/lib/node_modules/.openclaw-*` + 重装
- brew 的 openclaw 是 GUI 版（Cask），不是命令行版，不要混用

#### 2. V2RayXS TUN 模式风险（严重）
- TUN 模式创建虚拟网卡接管所有流量，会修改系统路由表
- 关闭 TUN 后**不会自动恢复默认路由**，导致除局域网外所有网络不可达
- 修复：`sudo route add default <网关IP>`
- 建议：用 PAC 模式代替 TUN，PAC 自带智能分流且不修改路由表

#### 3. 代理故障连锁反应
- 代理不通 → LLM API 不可达 → openclaw 所有 agent 报 403/timeout → cron 任务全部失败 → 飞书断连
- openclaw 会疯狂重试连接，产生 GB 级 xray 日志（debug 级别下每秒几十条）
- 修复：xray 日志级别从 debug 改为 warning

#### 4. DNS 污染
- 国内网络下 google.com 等域名会被 DNS 污染解析到假 IP
- curl 测试代理时用 `--socks5-hostname`（远端解析）而非 `--socks5`（本地解析）
- `curl -x socks5://` = 本地 DNS → 被污染；`curl --socks5-hostname` = 代理端 DNS → 正确

#### 5. openclaw 飞书连接排查
- 飞书不回复时先查 `~/.openclaw/logs/gateway.err.log`
- 常见原因：API 余额不足（403 预扣费失败）、网络不可达（ENETUNREACH）、session transcript 过大（400）
- gateway 配置在 `~/.openclaw/openclaw.json`，通过 stdin 传给 xray，无独立配置文件

#### 6. Mac Mini 网络架构
- en0=Ethernet, en1=Wi-Fi，默认路由走当前活跃接口
- V2RayXS 系统代理：HTTP 8001, SOCKS5 1081
- PAC 模式：ProxyAutoConfigEnable=1，按 pac.js 规则分流
- TUN 模式：接管全部流量，会添加静态路由到代理节点 IP 并删除默认路由

#### 7. 远程修复方案
- Mac Mini 开启「远程登录」→ Windows SSH 连接 → 命令行修复
- SSH 免密：将 Windows 公钥加入 Mac 的 `~/.ssh/authorized_keys`
- SSH 环境 PATH 不含 `/opt/homebrew/bin`，需手动 `export PATH=/opt/homebrew/bin:$PATH`

### 应用场景

- OpenClaw 升级后出现异常时的排查清单
- V2RayXS 代理故障的快速诊断和修复
- Mac Mini 远程运维

### 相关

- [[tech/wecom-automation]] — 类似的自动化运维经验
- 人物：TheOne（系统所有者）
- 项目：OpenClaw/Matrix
