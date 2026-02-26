---
last_updated: 2026-02-24
---

# 关系网络

记录与用户相关的人物及关系，帮助 AI 理解上下文。

<!--
此文件结构是动态的，随着人物信息积累自动调整。
重要人物的详细画像会拆分到 people/ 目录。
-->

## 核心关系

### [[people/xinyewang|XinYeWang]]

- **关系**：女朋友
- **背景**：医药投资人，深厚医药行业背景
- **相关项目**：Medicine/competition、Crawling/medicine

### [[people/rongsun|RongSun]]

- **关系**：合伙人
- **背景**：电商 AI 自动化领域
- **合作内容**：陪跑商家搭建 n8n 工作流 + AI 培训
- **团队**：[[people/binhou|BinHou]]（运营合伙人）、助理、[[people/ziyangzhou|周子阳]]（新招 AGENT 开发者）
- **相关项目**：ShopingAgent/LiangSanShi

### [[people/binhou|BinHou]]

- **关系**：RongSun 的合伙人（合作时间比用户更早）
- **角色**：运营侧，摸索 CC 底层框架
- **背景**：以前卖过海鲜，现专注与 RongSun 合作
- **谈判角色**：利益分配结构的主要介绍者，在评估会议中有发言权

### [[people/xiaoming|XiaoMing]]

- **关系**：朋友
- **背景**：视频号情感博主/网红
- **需求**：直播时 AI 实时辅助回答粉丝问题
- **相关项目**：Media/live-ai-assistant

### [[people/fangwang|FangWang]]

- **关系**：前主管（饿了么时期）
- **背景**：阿里/饿了么算法主管 → 智谱垂直模型训练 → 创业（AI 定制）
- **价值**：职业建议、行业资源（工业智造/医疗方向招聘）
- **互动**：2026-02-02 见面聊职业规划

### [[people/xiaoxiaohu|XiaoXiaoHu]]

- **关系**：朋友
- **背景**：欧美药妆 CEO
- **需求**：用 AI/RPA 替代助理处理 BD 达播业务流程
- **相关项目**：Media/dermina

### [[people/eula|Eula]]

- **关系**：前妻（已离婚）
- **背景**：自媒体公司创业者，孵化内容，对业务非常了解
- **影响**：离婚是用户辞职创业的重要催化剂，认为用户在舒适圈无成长

### [[people/yixuanli|YiXuanLi]]

- **关系**：朋友
- **背景**：开 SPA 店，住上海，每天杭州-上海通勤，有孩子

## 关系索引

| 人物 | 关系 | 领域 | 相关项目 |
|------|------|------|----------|
| [[people/xinyewang\|XinYeWang]] | 女朋友 | 医药投资 | Medicine/competition, Crawling/medicine |
| [[people/rongsun\|RongSun]] | 合伙人 | 电商 AI | ShopingAgent/LiangSanShi |
| [[people/binhou\|BinHou]] | RongSun 合伙人 | 运营 | RongSun 团队 |
| [[people/xiaoming\|XiaoMing]] | 朋友 | 直播/网红 | Media/live-ai-assistant |
| [[people/fangwang\|FangWang]] | 前主管 | 算法/AI创业 | 职业建议 |
| [[people/xiaoxiaohu\|XiaoXiaoHu]] | 朋友 | 欧美药妆 CEO | Media/dermina |
| [[people/eula\|Eula]] | 前妻 | 自媒体创业 | - |
| [[people/yixuanli\|YiXuanLi]] | 朋友 | SPA 店 | - |
| [[people/ziyangzhou\|周子阳]] | RongSun 员工 | AI-Agent 开发 | RongSun 团队 |

## AI Agent 体系（截至 2026-02）

用户同时运维两套 AI 系统，通过 GitHub 做信息中转：

| 系统 | 平台 | 设备 | 用途 |
|------|------|------|------|
| Claude Code | Windows 电脑 | 日常开发机 | 项目开发、知识管理、个人进化系统 |
| Matrix (OpenClaw) | Mac mini (24/7) | 服务器 | 飞书消息、定时任务、多 Agent 管理、小红书发帖 |

Matrix 下辖 4 个 agent：main(Matrix)、xinye（trusted 权限）、qianhong（basic 权限）、yanxu（basic 权限），互相隔离。
