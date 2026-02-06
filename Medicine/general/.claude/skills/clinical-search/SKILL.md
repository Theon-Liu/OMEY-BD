---
name: clinical-search
description: 从 ClinicalTrials.gov 搜索临床试验数据。当需要查找临床试验注册信息、试验状态、入组标准时使用。
allowed-tools: WebFetch, WebSearch, mcp__playwright__*
---

# ClinicalTrials.gov 临床试验搜索

## 使用方法

```
/clinical-search [药品名/靶点] [适应症] [阶段]
```

## 搜索流程

### 1. 构建搜索 URL

基础 URL: `https://clinicaltrials.gov/search`

参数组合：
- `term`: 药品名称或靶点
- `cond`: 适应症/疾病
- `phase`: Phase 1, Phase 2, Phase 3, Phase 4
- `status`: Recruiting, Active, Completed

### 2. 使用 Playwright 访问

```
mcp__playwright__browser_navigate → 访问搜索页面
mcp__playwright__browser_snapshot → 获取页面结构
mcp__playwright__browser_click → 点击搜索结果
```

### 3. 提取关键数据

必须提取的字段：
- NCT Number (试验编号)
- Study Title (试验标题)
- Status (状态)
- Phase (阶段)
- Enrollment (入组人数)
- Start Date / Completion Date
- Sponsor (申办方)
- Primary Outcome (主要终点)

### 4. 输出格式

```markdown
## 临床试验搜索结果

**搜索条件**: [药品] + [适应症] + [阶段]
**搜索时间**: YYYY-MM-DD
**数据来源**: ClinicalTrials.gov

| NCT编号 | 标题 | 阶段 | 状态 | 入组 | 申办方 |
|---------|------|------|------|------|--------|
| NCTxxxx | ... | Ph2 | 招募中 | 100 | ... |

### 详细信息

#### NCTxxxxxxxx
- **主要终点**: ...
- **次要终点**: ...
- **入排标准**: ...
```

## 备选方案

如果 ClinicalTrials.gov 访问失败：
1. 尝试 WebFetch 直接抓取
2. 使用 WebSearch 搜索缓存页面
3. 告知用户并请求手动提供数据
