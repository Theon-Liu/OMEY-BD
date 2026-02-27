---
last_updated: 2026-02-26
---

# 项目进展总览

所有项目的状态、优先级和下一步行动。详细进度见各项目的 `.context/progress.md`。

## 进行中

### 自己的项目

| 项目 | 状态 | 优先级 | 下一步 |
|------|------|--------|--------|
| Evolution | 开发中 | 高 | 知识库向量搜索已完成（LanceDB），继续完善 |
| OpenClaw/Matrix | 运行中 | 高 | 完整生态已建成：4 Agent 三级权限、7 引擎搜索矩阵、9 个 Cron 自动化、飞书 130 权限集成、云端 ECS 混合部署、clawsec 安全套件。2/26 修复升级连锁故障，版本 2026.2.24。短板：API 余额管理、TUN 模式风险、代理单点故障（截至 2026-02） |
| Recording | 开发中 | 中 | 钉钉文档读取已完成，待处理更多录音 |
| PersonalResume | 进行中 | 高 | 正在准备大厂面试，简历和面试话术迭代中 |

### 帮人做的项目

| 项目 | 帮谁 | 状态 | 优先级 | 下一步 |
|------|------|------|--------|--------|
| Medicine/competition | XinYeWang | MVP完成 | 高 | 实际使用验证 |
| Medicine/general | XinYeWang | 进行中 | 中 | 逸达-金赛合作协议已OCR转Markdown（115页） |
| Medicine/ppt | XinYeWang | 完成 | 中 | 7个IVF产品PPT已生成（金赛恒/金赛佳/金赛欣/赛增/金赛增/金磊/金赛捷） |
| Crawling/medicine | XinYeWang | 待开发 | 中 | 确定爬取目标 |
| Media/live-ai-assistant | XiaoMing | MVP完成 | 中 | 部署测试 |
| Media/dermina | XiaoXiaoHu | 交付中 | 中 | wechat_co_add_kol 飞书字段驱动重构完成（已申请/已通过/已拉群状态机），消除本地文件依赖 |
| ShopingAgent/LiangSanShi | RongSun | 方案设计中 | 高 | 完成工作流搭建 |

### 创业相关

| 项目 | 方向 | 状态 | 优先级 | 下一步 |
|------|------|------|--------|--------|
| ZhaoPin | 为合作的创业公司招聘 | 筛选简历中 | 高 | 安排面试 |

## 探索中

| 项目 | 方向 | 状态 | 备注 |
|------|------|------|------|
| Media/AIKOL | AI 博主 | 构思中 | 还没想好怎么做 |
| Education | 教育创业 | 了解中 | 探索方向 |
| crypyto | 加密货币 | 了解中 | 探索方向 |
| AIParadigm/General | AI 范式 | 了解中 | 学习使用技巧 |

## 待启动

| 项目 | 目的 | 触发条件 |
|------|------|----------|
| PersonalResume | 个人简历 | 准备面试大厂时 |

## 暂停/归档

| 项目 | 原因 | 日期 |
|------|------|------|
| ClaudeEnv | 暂不需要 | 2026-01-31 |

---

## 更新日志

- **2026-02-26**：OpenClaw 升级连锁故障修复（TUN→PAC、路由表恢复、节点切换、API provider 添加、飞书恢复）
- **2026-02-25**：新增 Medicine/ppt（帮 XinYeWang 生成7个IVF产品介绍PPT）
- **2026-02-24**：从 open-claw 同步信息，新增 OpenClaw/Matrix 项目，更新 dermina 进展
- **2026-02-23**：dermina wechat_co_add_kol 飞书字段驱动重构完成，Step2/Step3 从本地 JSON 文件改为飞书三字段状态机
- **2026-02-11**：dermina 双平台 exe 打包完成，build 目录结构统一，CLAUDE.md/README.md 重构
- **2026-02-11**：dermina scraper 打包 exe 交付（全字段采集18字段、飞书去重翻页、PyInstaller 打包）
- **2026-02-10**：Medicine/general 新增，逸达-金赛合作协议扫描版PDF（115页）OCR转Markdown完成
- **2026-02-10**：dermina 友望 scraper 完成（登录检测+月榜切换+列表提取+联系方式正则提取），知识库新增 7 条踩坑经验
- **2026-02-10**：dermina scraper MVP 完成（登录+弹窗+Shadow DOM穿透+数据提取+飞书写入）
- **2026-02-10**：新增 Media/dermina（帮 XiaoXiaoHu 评估 BD 自动化方案）
- **2026-02-09**：Evolution 知识库向量搜索完成；me-update 与 knowledge 统一入口
- **2026-01-31**：初始化项目全景
