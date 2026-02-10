---
description: 录音档案索引 - 记录所有处理过的录音
tags:
  - index
  - recording
---

# 录音档案索引

## 常用说话人

| ID        | 档案                    | 关系          | 说明              |
| --------- | --------------------- | ----------- | --------------- |
| me        | `me/PROFILE.md`       | 用户本人        | -               |
| xinyewang | `people/xinyewang.md` | 女朋友         | 医药投资人           |
| rongsun   | `people/rongsun.md`   | 合伙人         | 电商 AI 自动化       |
| binhou    | `people/binhou.md`    | rongsun的合伙人 | 辅助rongsun，以前卖海鲜 |
| xiaoming  | `people/xiaoming.md`  | 朋友          | 视频号情感博主         |

| fangwang  | `people/fangwang.md`  | 前主管        | 阿里/饿了么算法主管，现创业 |
| eula      | `people/eula.md`      | 前妻          | 自媒体公司创业者        |

*新人物需先在 `~/.claude/evolution/people/` 创建档案*

---

## 2025-11

### 1. 算法行业分享与 AI 创业探讨

```yaml
id: 2025-11-14_algo-industry-ai-startup
date: 2025-11-14
duration: ~1h21m
status: processed
links:
  main: https://my.feishu.cn/docx/RUxXdLzWNoOga1xsnrhcb6inn2e
  transcript: https://my.feishu.cn/docx/KfXBdQMLhofBj7xp4FEch7I1neb
  raw: raw_recording/2025-11-14_algo-industry-ai-startup/
  detail: archives/2025-11-14_algo-industry-ai-startup.md
speaker_map:
  说话人 1: me
  说话人 2: rongsun
  说话人 3: binhou
extracted:
  knowledge: 2
  people: 2
  timeline: 1
  actions: 3
```

**背景**：与 rongsun、binhou 线下交流（杭州余杭），分享算法行业经验，探讨 AI 创业方向

**关键结论**：
- 算法高阶能力是发现和定义问题，而非执行（7升8的关键）
- 业务模式决定算法高度（拼多多 > 淘宝/饿了么）
- rongsun 的创业路径：AI 培训切入 → 了解业务 → 深入行业 → 卖"军火库"
- 通用铲子易被迭代，真正有价值的是深入行业 + AI 提效
- 算法从业者优势：懂底层原理，学东西快（从道出发 vs 从术出发）

**行动项**：
- [ ] 后续与 rongsun 深入交流合作可能性
- [ ] 继续补 AI 相关知识（AIGC、工作流、agent 等）
- [ ] 探索跨境业务 + AI 的结合点

👉 **详细分析**：[[2025-11-14_algo-industry-ai-startup]]

---

## 2026-02

### 1. 合伙人谈判

```yaml
id: 2026-01-30_partner-negotiation
date: 2026-01-30
duration: 1.5h
status: processed
links:
  main: https://my.feishu.cn/docx/OUD1dug8BoQ0hTx405zcshnCn2f
  detail: archives/2026-01-30_partner-negotiation.md
speaker_map:
  说话人 1: binhou
  说话人 2: me
  说话人 3: rongsun
extracted:
  knowledge: 1
  people: 2
  timeline: 1
  actions: 3
```

**背景**：与 rongsun 试合作一个月（无薪交付两家客户）后的合伙人身份谈判，不顺利

**关键结论**：
- 对方认为"未达合伙人标准"，用"维度论"和"合伙人逻辑"框架否定诉求
- 未给出明确的股权、分红、时间表
- 逻辑漏洞：双重标准、责任归因不对等、考核标准模糊

**行动项**：
- [ ] 下次谈判要求明确条件（股权、分红、决策权、时间表）
- [ ] 准备筹码：已交付两家客户、算法背景、大厂选择
- [ ] 设置底线：无明确协议则按市场价拿工资

👉 **详细分析**：[[2026-01-30_partner-negotiation]]

---

### 2. 职业规划咨询 - 与前主管 FangWang

```yaml
id: 2026-02-02_career-advice-fangwang
date: 2026-02-02
duration: 47m42s
status: processed
links:
  transcript: D:\CladueProject\Recording\transcript_0202.txt
  dingtalk_folder: https://alidocs.dingtalk.com/i/nodes/Amq4vjg890QaGqavtQ3zKLQ7J3kdP0wQ
  raw: raw_recording/2026-02-02_career-advice-fangwang/
  detail: archives/2026-02-02_career-advice-fangwang.md
speaker_map:
  刘博: me
  fangwang: fangwang
extracted:
  knowledge: 3
  people: 1
  timeline: 1
  actions: 5
```

**背景**：主动约前主管 fangwang 见面，咨询职业规划和创业方向

**关键结论**：
- 做 n8n 培训对算法是贬值，培训做一年就够了
- 算法要往 agent 调度/评测方向走
- 工业制造是 AI 落地好方向（大小模型结合）
- 保证不贬值是第一优先级
- 卖 TOKEN 是伪命题，要能规模化

**行动项**：
- [ ] 考虑工业制造方向
- [ ] 了解 agent 调度/评测技术
- [ ] 给培训业务设时间限制
- [ ] 后续约 fangwang 深聊
- [ ] 了解 fangwang 介绍的算法岗位机会

👉 **详细分析**：[[2026-02-02_career-advice-fangwang]]

---

## 模板

添加新录音时复制：

```markdown
### N. [标题]

\`\`\`yaml
id: YYYY-MM-DD_slug
date: YYYY-MM-DD
duration: Xh
status: pending
links:
  main: url
  transcript: url  # 可选
speaker_map:
  说话人 1: null
  说话人 2: null
extracted:
  knowledge: 0
  people: 0
  timeline: 0
  actions: 0
\`\`\`

**主题**：简短描述

**关键内容**：*待处理*

**行动项**：*待处理*
```
