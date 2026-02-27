# 三端协作架构：Mac Mini + Windows + 阿里云 ECS

> 更新时间：2026-02-26
> 版本：v1.0

## 1. 全局架构图

```
┌─────────────────────────────────────────────────────────────┐
│                   Mac Mini (家庭局域网)                       │
│                   OpenClaw 中枢 · 24/7 运行                  │
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌────────┐ ┌────────┐           │
│  │ Matrix🔮 │ │  xinye   │ │qianhong│ │ yanxu  │           │
│  │  admin   │ │  admin   │ │trusted │ │ basic  │           │
│  └────┬─────┘ └────┬─────┘ └───┬────┘ └───┬────┘           │
│       └─────────────┴───────────┴──────────┘                │
│                  OpenClaw Gateway                            │
│                  ↕ WebSocket          ↕ SSH Tunnel           │
│                  飞书 IM               (18790→18789)         │
│                  V2RayXS (PAC)                               │
└──────────┬──────────────────────────────┬───────────────────┘
           │ GitHub (异步)                 │ SSH Tunnel (实时)
┌──────────▼──────────────┐   ┌───────────▼───────────────────┐
│  Windows (开发机)        │   │  阿里云 ECS (106.14.38.162)    │
│  Claude Code CLI         │   │  OpenClaw 云端节点              │
│                          │   │                               │
│  ┌────────────────────┐  │   │  ┌─────┐ ┌────────┐ ┌─────┐  │
│  │ Claude Code Agent  │  │   │  │main │ │searcher│ │mail │  │
│  │ (按需启动)          │  │   │  └─────┘ └────────┘ └─────┘  │
│  └────────────────────┘  │   │  ┌─────────┐ ┌───────────┐   │
│  ~/.claude/evolution/    │   │  │collector│ │ monitor   │   │
│  项目代码仓库             │   │  └─────────┘ └───────────┘   │
└──────────────────────────┘   └───────────────────────────────┘
```

## 2. 三端定位与分工

### 2.1 角色定义

| 维度 | Mac Mini | Windows | 阿里云 ECS |
|------|----------|---------|-----------|
| 定位 | AI 中枢 | 开发工作站 | 云端执行节点 |
| 运行模式 | 24/7 常驻 | 按需启动 | 24/7 常驻 |
| 核心能力 | Agent 调度、飞书交互、浏览器自动化 | 代码开发、项目管理、深度分析 | 国内直连、邮件、数据采集 |
| 网络特点 | 需代理访问外网 | 需代理访问外网 | 国内直连，无需代理 |
| 交互入口 | 飞书消息 | 终端 CLI | 无直接入口（被调度） |

### 2.2 各端详细职责

**Mac Mini — AI 中枢**
- OpenClaw Gateway + 4 个本地 Agent（Matrix/xinye/qianhong/yanxu）
- 飞书 WebSocket 长连接（130 项权限，多用户绑定）
- 9 个 Cron 自动化任务（晨报、进化评分、记忆整理、自愈巡检等）
- 浏览器自动化（Playwright，小红书/雪球等平台操作）
- SSH Tunnel Client → 调度云端 Agent
- 每日 Git Push 同步 workspace 到 GitHub

**Windows — 开发工作站**
- Claude Code CLI（代码开发、文件编辑、项目搭建、深度分析）
- 个人进化系统（`~/.claude/evolution/`）
- API 切换工具（`api_switch/`，管理 7 个 API 配置）
- 会话数据导出（`export-sessions.ps1`）
- 通过 GitHub 与 OpenClaw 异步协作
- SSH 远程修复 Mac Mini

**阿里云 ECS — 云端执行节点**
- 5 个云端 Agent（main/searcher/collector/monitor/mailer）
- 国内 API 直连（无代理延迟，避免本地代理瓶颈）
- 邮件发送（163 SMTP）
- 数据采集（国内平台爬取）
- 通过 SSH Tunnel 接受 Mac Mini 调度

## 3. 通信架构

### 3.1 三条通信链路

```
① Mac Mini ←→ 阿里云 ECS    SSH Tunnel (18790→18789)    实时，双向
② Mac Mini ←→ Windows       GitHub 异步中转              每日同步
③ Mac Mini ←→ 飞书用户       WebSocket 长连接             实时，双向
```

### 3.2 数据流向

```
用户需求 (飞书)
    ↓
Mac Mini / Matrix 接收
    ├─ 本地可处理 → 本地 Agent 执行
    ├─ 需要国内直连 → SSH Tunnel → 云端 Agent 执行
    └─ 需要开发支持 → GitHub for-claude/ → Claude Code 读取

Claude Code 产出
    ↓
Git Push → GitHub
    ↓
Mac Mini 每日 Git Pull → Matrix 读取并整合
```

### 3.3 信息中转机制

| 方向 | 路径 | 频率 |
|------|------|------|
| OpenClaw → Claude Code | `for-claude/` 目录 → GitHub | 每日 1:00 自动推送 |
| Claude Code → OpenClaw | `evolution/` 目录 → GitHub | 手动推送 |
| Agent 间通信 | 各 Agent `INBOX.md` | 异步，下次启动时读取 |

## 4. 当前痛点分析

### 4.1 单点故障：代理依赖

```
代理断 → API 不可达 → 所有 Agent 报错 → Cron 级联超时
       → 自愈系统也挂（自愈本身要调 API）
       → 飞书 WebSocket 断连
       → 整个系统瘫痪（2 月曾持续 5 天）
```

这是最严重的架构缺陷。Mac Mini 的所有 AI 能力都依赖代理出网。

### 4.2 协作延迟：GitHub 异步

- Claude Code ↔ OpenClaw 通过 GitHub 中转，最快也是每日同步
- 紧急任务无法实时传递
- 手动 push/pull 容易遗忘

### 4.3 云端利用不足

- ECS 有国内直连优势，但目前只做邮件和采集
- 没有承担 API 调用的备份角色
- Mac Mini 代理断时，ECS 本可以接管部分 AI 任务

### 4.4 监控盲区

- Mac Mini 故障时，没有外部监控能发现
- 自愈依赖 API → 代理断时自愈也失效
- Windows 端没有自动感知 Mac Mini 状态的机制

## 5. 优化方案

### 5.1 ECS 作为 API 网关（解决单点故障）

核心思路：让 ECS 成为 AI API 的备用通道，Mac Mini 代理断时自动切换。

```
Mac Mini Agent 调用 AI API
    ├─ 正常：本地代理 → 外网 API（现有链路）
    └─ 代理断：SSH Tunnel → ECS 代理转发 → 外网 API（新增链路）
```

实现方式：
- ECS 部署一个轻量 API 代理（nginx 反向代理或简单 Python 转发）
- Mac Mini 的 API 调用增加 fallback 逻辑：本地代理超时 → 走 ECS
- SSH Tunnel 走局域网，不依赖外网代理

收益：代理断时系统不再完全瘫痪，至少 AI 对话能力保持。

### 5.2 ECS 外部健康监控（解决监控盲区）

```
ECS cron (每 5 分钟)
    ├─ ping Mac Mini SSH 端口 → 不通 → Server酱通知
    ├─ 检查 OpenClaw Gateway 状态 → 异常 → Server酱通知
    └─ 检查飞书 WebSocket → 断连 → Server酱通知
```

ECS 不依赖代理，可以稳定运行监控。Mac Mini 挂了，ECS 能第一时间通知你。

### 5.3 准实时协作通道（解决 GitHub 延迟）

当前 GitHub 每日同步太慢。两个改进方向：

**方案 A：提高 Git 同步频率**
- Mac Mini cron 从每日 1:00 改为每 2 小时
- Claude Code 侧加 hook，commit 后自动 push
- 成本低，但仍有小时级延迟

**方案 B：ECS 作为消息中继**
```
Claude Code → SSH/API → ECS → SSH Tunnel → Mac Mini
```
- ECS 上部署简单的消息队列（文件即队列）
- Claude Code 通过 SSH 写入 ECS
- Mac Mini 通过 SSH Tunnel 轮询读取
- 可实现分钟级协作

推荐先做 A，需要时再升级到 B。

### 5.4 任务路由优化

让 Matrix 根据任务特征智能路由到最合适的执行端：

| 任务类型 | 最佳执行端 | 原因 |
|---------|-----------|------|
| 国内平台数据采集 | ECS | 直连快，无代理延迟 |
| 邮件发送 | ECS | 163 SMTP 国内直连 |
| 国内 API 调用 | ECS | 飞书/钉钉等国内服务 |
| 需要代理的搜索 | Mac Mini | 有 V2RayXS |
| 浏览器自动化 | Mac Mini | 有 Playwright |
| 飞书交互 | Mac Mini | WebSocket 长连接 |
| 代码开发 | Windows | Claude Code 擅长 |
| 深度分析/调研 | Windows | Claude Code 上下文大 |

## 6. 实施优先级

| 优先级 | 方案 | 复杂度 | 收益 |
|--------|------|--------|------|
| P0 | ECS 外部健康监控 | 低（一个 cron 脚本） | 消除监控盲区 |
| P1 | ECS API 网关 fallback | 中（nginx + fallback 逻辑） | 消除单点故障 |
| P2 | 提高 Git 同步频率 | 低（改 cron 频率） | 改善协作延迟 |
| P3 | 任务路由优化 | 高（需改 Matrix 调度逻辑） | 提升整体效率 |
| P4 | ECS 消息中继 | 中（部署消息队列） | 实时协作 |

## 7. 目标架构（优化后）

```
┌─────────────────────────────────────────────────────────────┐
│                   Mac Mini — AI 中枢                         │
│  4 本地 Agent + 飞书 + 浏览器 + Cron                         │
│  API 调用：本地代理(主) → ECS 转发(备)                        │
└──────┬──────────────────────────────┬───────────────────────┘
       │ GitHub (每2h同步)             │ SSH Tunnel
┌──────▼──────────────┐   ┌───────────▼───────────────────────┐
│  Windows — 开发站    │   │  阿里云 ECS — 云端节点 + 运维守护   │
│  Claude Code         │   │  5 云端 Agent                     │
│  commit hook 自动推送 │   │  + API 网关 fallback              │
│                      │   │  + 外部健康监控 (→ Server酱)       │
│                      │   │  + 国内直连任务                    │
└──────────────────────┘   └───────────────────────────────────┘
```

核心改变：ECS 从单纯的"执行节点"升级为"执行节点 + 运维守护 + API 备份"，
形成 Mac Mini 和 ECS 互相守护的双活架构。

## 8. OpenClaw vs Claude Code vs 脚本 — 能力对比

### 8.1 三种执行方式定位

| 维度 | OpenClaw Agent | Claude Code (SDK/-p) | 脚本 (Python/Bash) |
|------|---------------|---------------------|-------------------|
| 定位 | 通用 AI Agent 平台 | AI 开发者工具 | 确定性任务执行 |
| 运行模式 | 24/7 常驻，事件驱动 | 按需调用，任务完成即退出 | 按需/定时触发 |
| 自主决策 | 强（理解意图→规划→执行） | 强（代码领域最强） | 无（固定逻辑） |
| 持久记忆 | 原生支持（跨会话） | 会话级（session_id 恢复） | 无 |
| IM 集成 | 原生（飞书/Telegram/Discord） | 无 | 需自建 |
| 浏览器自动化 | 内置 Agent Browser | 通过 MCP/Playwright | Playwright 脚本 |
| 代码能力 | 能写但不是强项 | 最强（编辑/重构/调试） | 不适用 |
| 资源消耗 | 常驻 ~200MB + API token | 活跃时 ~270MB，空闲为 0 | 极低 |
| 成本 | 服务器 + API token（持续） | API token（按需） | 几乎为 0 |
| 适合场景 | 需要理解、判断、交互的任务 | 代码开发、深度分析 | 逻辑固定、重复执行的任务 |

### 8.2 判断标准：什么时候用什么

```
需要 AI 理解意图、做判断？
  ├─ 是 → 需要 Agent
  │   ├─ 需要 24/7 常驻 + IM 交互？ → OpenClaw Agent
  │   ├─ 需要代码开发/深度分析？ → Claude Code (SDK/-p)
  │   └─ 两者都需要？ → OpenClaw 调度 + Claude Code 执行
  └─ 否 → 脚本就够
      ├─ 逻辑固定、输入输出明确 → Python/Bash 脚本
      └─ 需要定时触发 → cron + 脚本
```

### 8.3 中枢选择：OpenClaw 为主，Claude Code 为引擎

OpenClaw 更适合做中枢，原因：
- 24/7 常驻运行，天然的调度中心
- 飞书入口统一所有交互（你和女朋友都通过飞书触发）
- 原生 Cron 调度，管理所有定时任务
- 多 Agent 权限隔离，安全可控
- 持久记忆，跨会话保持上下文

Claude Code 作为"代码执行引擎"被调用：
- Agent SDK 支持 Python/TS 编程调用（OpenClaw 可通过 shell 调用 `claude -p`）
- 按需启动，任务完成即退出，不浪费资源
- 代码能力最强（Pylint 8.9/10 vs OpenClaw 7.6/10）
- 支持 SSH 远程执行（可以从 Windows 操作 Mac Mini 和 ECS）

### 8.4 Windows Claude Code 直接操作云服务

Windows 上的 Claude Code 不只是"开发工具"，它可以直接：
- SSH 到 Mac Mini（`ssh theon@192.168.110.34`）执行命令
- SSH 到 ECS（`ssh root@106.14.38.162`）部署和管理
- 通过 Agent SDK 调用 ECS 上的服务
- 通过 GitHub Actions 触发 CI/CD 流水线

```
Windows Claude Code 的实际触达范围：
┌──────────────────────────────────────────────────┐
│  Windows Claude Code                              │
│  ├─ 本地文件系统（代码开发）                        │
│  ├─ SSH → Mac Mini（远程管理 OpenClaw）             │
│  ├─ SSH → ECS（远程管理云端服务）                    │
│  ├─ GitHub API（PR/Issue/Actions）                 │
│  └─ HTTP → 任何可达的 API                          │
└──────────────────────────────────────────────────┘
```

## 9. ECS 部署 OpenClaw vs Claude Code 对比

### 9.1 ECS 部署 OpenClaw

| 维度 | 评价 |
|------|------|
| 优势 | 24/7 常驻、国内直连、可接飞书/Telegram、Cron 原生支持 |
| 劣势 | 需代理才能调 Claude API、常驻消耗 token、运维复杂度高 |
| 资源需求 | 2-4 vCPU / 4-8GB RAM |
| 适合 | 国内平台采集、邮件、监控等不依赖海外 API 的任务 |
| 不适合 | 需要频繁调用 Claude/GPT API 的 AI 任务（ECS 出海慢） |

### 9.2 ECS 部署 Claude Code (Agent SDK)

| 维度 | 评价 |
|------|------|
| 优势 | 按需启动不浪费、代码能力强、SDK 可嵌入任何服务 |
| 劣势 | 不能常驻、无 IM 集成、需代理调 API、无持久记忆 |
| 资源需求 | 1 vCPU / 1GB RAM（官方推荐） |
| 适合 | 被其他系统调用执行代码任务、CI/CD、自动修复 |
| 不适合 | 需要 24/7 交互、需要飞书入口的场景 |

### 9.3 结论

ECS 上两者都受限于"出海需代理"。最佳策略：
- ECS 上跑 OpenClaw 处理**国内直连任务**（现有方案已正确）
- ECS 上跑脚本处理**固定逻辑任务**（监控、巡检、邮件）
- **不在 ECS 上跑需要频繁调 Claude API 的 AI 任务**（走 Mac Mini 代理更稳）

## 10. 子系统部署规划

### 10.1 需要 OpenClaw Agent 的（Mac Mini）

这些任务需要 AI 理解意图 + 24/7 常驻 + 飞书交互：

| 子系统 | Agent | 原因 |
|--------|-------|------|
| 飞书交互 + Gateway | Matrix | WebSocket 长连接，多用户路由 |
| 超级助理（晨报） | Matrix | 需要 AI 理解日程、聚合信息 |
| AI 进化系统 | Matrix | 需要 AI 自评打分 |
| 美股财富密码 | xinye | 需要 AI 深度分析 + 代理出海 |
| 记忆整理 | Matrix | 需要 AI 判断哪些过期 |
| 每周社区学习 | Matrix | 需要 AI 理解新功能 |
| qianhong 日常需求 | qianhong | 飞书绑定女朋友 |
| yanxu 基础对话 | yanxu | 飞书绑定其他用户 |

### 10.2 脚本就够的（不需要 AI 判断）

| 子系统 | 部署位置 | 触发方式 | 原因 |
|--------|---------|---------|------|
| Git 自动推送 | Mac Mini | cron 每日 1:00 | 固定 `git push` |
| 小红书 Session 保活 | Mac Mini | cron 每周三 | 固定 Playwright 流程 |
| API/Cookie 巡检 | **ECS** | cron 周一/四 | HTTP 请求检查，放 ECS 可监控 Mac |
| 自愈巡检 | **ECS** | cron 每 30 分钟 | 放 ECS 才能监控 Mac Mini |
| 邮件发送 | ECS | 被调用 | 163 SMTP 国内直连 |
| 健康监控 | **ECS** | cron 每 5 分钟 | 独立于 Mac Mini 才有意义 |

### 10.3 可以放云端 ECS 的

| 子系统 | 原因 |
|--------|------|
| 国内平台数据采集 | 直连快，无代理延迟 |
| 邮件发送 (mailer) | 163 SMTP 国内直连 |
| 健康监控 + 自愈巡检 | 独立于 Mac Mini，能监控本地故障 |
| API/Cookie 巡检 | 不依赖代理，ECS 直连各平台 |
| 搜索引擎（SerpAPI） | SerpAPI 本身要求直连不走代理 |

### 10.4 必须在 Mac Mini 本地的

| 子系统 | 原因 |
|--------|------|
| OpenClaw Gateway + 飞书 | WebSocket 长连接，核心入口 |
| 所有需要代理出海的 AI 任务 | V2RayXS 在 Mac Mini 上 |
| 浏览器自动化（小红书发帖） | 需要 GUI 环境 + 本地 cookie |
| 美股分析 (xinye) | 需要代理访问美股数据源 |

### 10.5 Windows Claude Code 负责的

| 子系统 | 原因 |
|--------|------|
| 代码开发/重构 | 代码能力最强 |
| 深度调研/分析 | 200K 上下文窗口 |
| 项目搭建/架构设计 | 文件编辑能力强 |
| SSH 远程管理 Mac/ECS | 故障修复、部署更新 |
| 知识库维护 (evolution/) | 个人进化系统在 Windows |

## 11. 局域网协作方案（Mac Mini ↔ Windows）

### 11.1 当前方案：GitHub 异步（每日同步）

```
Mac Mini → git push → GitHub → git pull → Windows
延迟：小时~天级
```

问题：太慢，紧急任务无法实时传递。

### 11.2 推荐方案：分层组合

```
┌─────────────────────────────────────────┐
│  实时层：SSH 直连（已有，零成本）          │
│  Windows ←SSH→ Mac Mini (192.168.110.34) │
├─────────────────────────────────────────┤
│  文件同步层：Syncthing（推荐新增）         │
│  双向实时同步指定目录                      │
├─────────────────────────────────────────┤
│  异步层：GitHub（保留，降为备份）           │
│  每日推送，作为离线备份和版本控制           │
└─────────────────────────────────────────┘
```

### 11.3 各方案对比

| 方案 | 延迟 | 复杂度 | 适合场景 |
|------|------|--------|---------|
| SSH 直连 | <10ms | 零（已有） | 远程命令、文件传输、故障修复 |
| SMB 共享 | 中 | 低（系统原生） | 共享工作目录、文件交换 |
| Syncthing | 近实时 | 低 | 代码/配置双向同步 |
| HTTP API | <10ms | 中 | 任务分发、状态查询 |
| NATS 消息总线 | <1ms | 中 | 事件驱动、高频消息 |
| A2A 协议 | <100ms | 高 | 标准化 Agent 间通信 |

### 11.4 最小可行方案（推荐先做）

1. **SSH**（已有）— 远程命令执行，Claude Code 直接 SSH 管理 Mac Mini
2. **Syncthing**（新增）— 双向实时同步 `for-claude/` 和 `evolution/` 目录
3. **GitHub**（保留）— 降为每日备份，不再是主要协作通道

这样 Claude Code 写入 `evolution/` → Syncthing 秒级同步到 Mac Mini → Matrix 立即可读。

## 12. A2A 协议评估

### 12.1 A2A 是什么

Google 主导的 Agent-to-Agent 开放协议（已捐赠 Linux Foundation）。
核心：让不同框架、不同机器上的 Agent 标准化通信。

- Agent Card：JSON 格式能力声明（`/.well-known/agent.json`）
- 通信：HTTP + SSE + JSON-RPC
- 任务生命周期：提交 → 执行 → 返回 Artifact
- 与 MCP 互补：MCP 提供工具，A2A 提供 Agent 间协作

### 12.2 对你的场景是否适合

**现阶段不推荐。** 原因：
- 你的 Agent 都在 OpenClaw 生态内，已有 INBOX.md 异步通信
- A2A 解决的是"不同框架、不同公司的 Agent 互通"，你不需要
- 引入 A2A 需要额外部署注册中心（如 Nacos），增加运维复杂度
- 你的规模（4+5 个 Agent）用 SSH + 文件 + HTTP 就够了

**未来可能需要的场景：**
- 如果你要让 OpenClaw Agent 和 Claude Code Agent 标准化通信
- 如果你要接入第三方 Agent 服务
- 如果 Agent 数量增长到 20+ 需要服务发现
