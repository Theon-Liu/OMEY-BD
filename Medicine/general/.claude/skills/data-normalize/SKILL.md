---
name: data-normalize
description: 将采集的数据标准化为统一格式。当需要整理、清洗、格式化数据时使用。
allowed-tools: Read, Write, Bash(python *)
---

# 数据标准化处理

## 使用方法

```
/data-normalize [数据文件/目录] [--output 输出格式]
```

## 标准化流程

### 1. 数据清洗

- 去除重复记录
- 处理缺失值
- 统一编码格式 (UTF-8)
- 修正明显错误

### 2. 字段映射

将不同来源的字段映射到标准字段：

| 标准字段 | ClinicalTrials | PubMed | 医药魔方 |
|---------|---------------|--------|---------|
| drug_name | Intervention | - | 药品名称 |
| target | - | - | 靶点 |
| indication | Condition | MeSH | 适应症 |
| phase | Phase | - | 阶段 |
| status | Status | - | 状态 |

### 3. 数据可信度标注

每条数据必须标注来源和可信度：

```yaml
data_point:
  value: "ORR 45%"
  source: "NCT12345678"
  source_type: "RCT"
  confidence: "high"
  retrieved_date: "2026-01-28"
```

可信度等级：
- **high**: RCT、注册数据、同行评审论文
- **medium**: 会议摘要、Poster
- **low**: 新闻稿、卖方材料
- **unverified**: 未经验证

### 4. 输出格式

#### JSON 格式
```json
{
  "pipeline": {
    "name": "药品名称",
    "target": "靶点",
    "indication": "适应症",
    "phase": "Phase 2"
  },
  "clinical_data": [
    {
      "trial_id": "NCTxxxxxxxx",
      "endpoints": {...},
      "confidence": "high"
    }
  ],
  "metadata": {
    "normalized_date": "2026-01-28",
    "data_sources": ["ClinicalTrials.gov", "PubMed"]
  }
}
```

#### Markdown 表格格式
```markdown
| 字段 | 值 | 来源 | 可信度 |
|------|-----|------|--------|
| ORR | 45% | NCT123 | high |
```

### 5. 验证规则

- 数值范围检查 (如 ORR 0-100%)
- 日期格式验证
- 必填字段检查
- 交叉验证 (多来源比对)
