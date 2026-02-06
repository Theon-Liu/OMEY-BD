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

*新人物需先在 `~/.claude/evolution/people/` 创建档案*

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
