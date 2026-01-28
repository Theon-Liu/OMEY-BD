---
name: pubmed-search
description: 从 PubMed 检索医学文献。当需要查找论文、临床研究结果、综述文章时使用。
allowed-tools: WebFetch, WebSearch, mcp__playwright__*
---

# PubMed 文献检索

## 使用方法

```
/pubmed-search [关键词] [--filter 过滤条件]
```

## 搜索流程

### 1. 构建搜索策略

PubMed 搜索语法：
- AND/OR/NOT 布尔运算
- [Title/Abstract] 限定字段
- [MeSH Terms] 医学主题词
- 日期范围: YYYY/MM/DD:YYYY/MM/DD[dp]

示例：
```
(drug_name[Title/Abstract]) AND (indication[MeSH Terms]) AND (clinical trial[pt])
```

### 2. 访问 PubMed

基础 URL: `https://pubmed.ncbi.nlm.nih.gov/`

使用 WebFetch 或 Playwright：
```
WebFetch: https://pubmed.ncbi.nlm.nih.gov/?term=搜索词
```

### 3. 提取文献信息

必须提取的字段：
- PMID (PubMed ID)
- Title (标题)
- Authors (作者)
- Journal (期刊)
- Publication Date (发表日期)
- Abstract (摘要)
- DOI

### 4. 证据等级评估

| 证据类型 | 权重 |
|---------|------|
| 系统综述/Meta分析 | 最高 |
| RCT 随机对照试验 | 高 |
| 队列研究 | 中 |
| 病例报告 | 低 |
| 专家意见 | 最低 |

### 5. 输出格式

```markdown
## PubMed 文献检索结果

**搜索词**: [关键词]
**检索时间**: YYYY-MM-DD
**结果数量**: X 篇

### 关键文献

#### 1. [标题]
- **PMID**: xxxxxxxx
- **期刊**: Journal Name, YYYY
- **证据等级**: RCT
- **摘要**: ...
- **关键发现**: ...

#### 2. [标题]
...
```

## 文献筛选优先级

1. 近 5 年发表
2. 高影响因子期刊 (IF > 10)
3. RCT 或 Meta 分析
4. 与目标适应症直接相关
