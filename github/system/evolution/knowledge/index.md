---
last_updated: 2026-02-26
---

# 个人知识库

存储 AI 不知道的行业 know-how、专业经验、领域洞察。

## 知识来源

| 来源 | 说明 |
|------|------|
| 自己的经验 | 踩过的坑、总结的方法论、行业洞察 |
| 他人的知识 | 会议中学到的、专家分享的、合作伙伴的经验 |
| 录音提取 | 从会议录音转录文本中提取的知识点 |

## 领域索引

| 领域 | 文件 | 条目数 | 说明 |
|------|------|--------|------|
| 医药/AI+CRO | medicine/ai-cro.md | 1 | AI Agent 在 CRO 各环节的真实作用评估 |
| 医药/公司分析 | medicine/dip-analysis.md | 1 | 深度智耀（DIP）公司尽调与风险分析 |
| 技术/API逆向 | tech/dingtalk-internal-api.md | 1 | 钉钉文档内部 API 逆向方案（绕过 orgAuthLevelNotEnough） |
| 技术/扫描PDF OCR | tech/scan-pdf-ocr.md | 1 | 扫描版PDF转Markdown全链路：PyMuPDF+OCR API踩坑、模型选择、超时优化、图片压缩 |
| AI职业/算法定位 | ai-career/algorithm-positioning.md | 1 | 算法工程师在 AI 时代的职业定位（来自 fangwang） |
| AI职业/工业制造 | ai-career/industrial-manufacturing.md | 1 | 工业制造 AI 落地方向（大小模型结合） |
| AI职业/垂直模型趋势 | ai-career/vertical-model-training-trend.md | 1 | SFT 场景为什么在减少（基模变强的影响） |
| AI职业/推荐vs大模型 | ai-career/llm-vs-recsys.md | 1 | 大模型对推荐系统提升有限的原因 |
| AI职业/电商AI分析 | ai-career/ecommerce-ai-analysis.md | 1 | 电商 AI 算法需求分析（平台vs商家） |
| AI职业/Agent技术栈 | ai-career/agent-tech-stack.md | 1 | Agent 调度/评测技术栈详解 |
| AI职业/创业模式 | ai-career/startup-business-model.md | 1 | 创业商业模式判断框架（规模化、闭环） |
| AI职业/高阶能力 | ai-career/algo-senior-capability.md | 1 | 算法7→8的关键：发现和定义问题（来自自身经验） |
| AI职业/业务决定天花板 | ai-career/business-determines-algo-ceiling.md | 1 | 业务模式决定算法高度（拼多多vs淘宝/饿了么对比） |
| AI职业/课程商业模式 | ai-career/ai-course-business-model.md | 1 | AI 课程工厂商业模式（产品矩阵、竞品、关键逻辑） |
| AI职业/创业利益分配 | ai-career/startup-equity-structure.md | 1 | 创业公司利益分配层级结构（薪酬→提成→股权） |
| 电商/微信小店Scraper | ecommerce/wechat-store-scraper.md | 15 | 完整技术链路、Shadow DOM穿透、弹窗关闭、Cookie管理、popover提取、频率限制、方法论（模块: scraper_wxstore） |
| 电商/友望数据Scraper | ecommerce/youwang-scraper.md | 7 | 双页面系统、登录检测、Element UI选择器、联系方式提取、Tab累积、BD流程、跨平台对比（模块: scraper_youwang） |
| 新媒体/RongSun创业经验 | new-media/rongsun-experience.md | 1 | 微博网红经济早期、生鲜电商教训、IP变现、小红书种草鼻祖经验 |
| AI职业/RongSun创业路径 | ai-career/rongsun-startup-path.md | 1 | "铲子论"创业模式（培训切入→了解业务→卖军火库），与 FangWang 框架对比 |
| 谈判/创业谈判策略 | negotiation/startup-negotiation-tactics.md | 1 | 5种操控策略识别与防御（打压、道德绑架、模糊承诺、转移焦点、框架设定） |
| 技术/企业微信自动化 | tech/wecom-automation.md | 6 | API+RPA混合方案（对标影刀）、个人微信vs企业微信风险、API能力边界、开通踩坑（IP白名单死循环/动态IP/权限）、好友检测方案演进、PyInstaller打包踩坑（frozen导入/Tkinter布局/dll锁定） |
| 技术/OpenClaw运维 | tech/openclaw-ops.md | 7 | npm升级风险、V2RayXS TUN模式路由表损坏、代理故障连锁反应、DNS污染排查、飞书连接排查、Mac Mini网络架构、远程SSH修复方案 |
| 技术/OpenClaw生态架构 | tech/openclaw-ecosystem.md | 8 | 多Agent架构（4 agent三级权限）、搜索能力矩阵（7引擎）、云端ECS混合部署、9个Cron自动化、飞书深度集成（130权限）、安全套件、浏览器自动化、Claude Code双向协作 |
| 技术/Claude Code Hooks+飞书 | tech/claude-code-hooks-feishu.md | 3 | 三层权限系统（白名单+Haiku审批+deny）、飞书Webhook通知替代Server酱、与OpenClaw飞书集成不冲突 |

<!--
示例：
| 医药投资 | medicine/ | 5 | 管线评估、行业潜规则 |
| 电商运营 | ecommerce/ | 3 | 供应链、定价策略 |
| AI 应用 | ai/ | 8 | prompt 技巧、工作流设计 |
-->

## 知识条目模板

```markdown
## [知识标题]

- **来源**：[自己/他人姓名/录音]
- **日期**：YYYY-MM-DD
- **领域**：[领域标签]
- **置信度**：[高/中/低]

### 内容

[具体知识内容]

### 应用场景

[什么情况下可以用到这个知识]

### 相关

- [关联的人物/项目/其他知识]
```

## 录音来源

录音原始文件和转录文本存放在：`D:\CladueProject\Recording\`

处理流程：
1. 录音 → 第三方软件转录 → 文本文件
2. 使用 `/recording` 命令处理转录文本
3. 提取的知识写入对应领域文件
4. 录音元信息记录到 `me/recordings/`
