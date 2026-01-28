# 输入文件目录
# Inputs Directory

## 用途

存放每次管线分析任务的输入资料。每个项目创建独立子目录。

## 目录结构

```
inputs/
├── {project_name}/           # 按项目名称创建子目录
│   ├── _manifest.yaml        # 文件清单（必须）
│   ├── seller_deck.pdf       # 卖方材料
│   ├── term_sheet.pdf        # 交易条款
│   ├── clinical_data.xlsx    # 临床数据
│   └── ...
```

## 文件清单模板 (_manifest.yaml)

每个项目目录必须包含 `_manifest.yaml`，说明各文件用途和可信度：

```yaml
project:
  name: "项目名称"
  asset: "资产名称"
  date: "2026-01-27"
  analyst: "分析师"

files:
  - filename: "seller_deck.pdf"
    type: seller_material      # 文件类型
    description: "卖方提供的项目介绍PPT"
    trust_level: low           # 可信度: low/medium/high
    contains:                  # 包含的信息类型
      - pipeline_overview
      - efficacy_claims
      - market_size
    notes: "需要外部验证所有疗效声明"

  - filename: "term_sheet.pdf"
    type: deal_document
    description: "交易条款清单"
    trust_level: medium
    contains:
      - upfront_payment
      - milestones
      - royalties
    notes: "法务需复核"

  - filename: "phase2_topline.xlsx"
    type: clinical_data
    description: "Phase 2 顶线数据"
    trust_level: medium
    source: "卖方提供，声称来自 NCT12345678"
    contains:
      - efficacy_endpoints
      - safety_data
    validation_needed:
      - "核对 ClinicalTrials.gov 注册信息"
      - "查找是否有公开发表"
```

## 文件类型定义

| type | 说明 | 默认可信度 | 处理方式 |
|------|------|------------|----------|
| `seller_material` | 卖方PPT/材料 | low | 必须外部验证 |
| `deal_document` | 交易文件 | medium | 法务复核 |
| `clinical_data` | 临床数据 | medium | 核对公开来源 |
| `regulatory_doc` | 监管文件 | high | 直接使用 |
| `publication` | 公开发表文献 | high | 直接使用 |
| `internal_analysis` | 内部分析 | medium | 检查方法论 |
| `competitor_info` | 竞品信息 | varies | 按来源判断 |

## 可信度等级

| trust_level | 含义 | 使用方式 |
|-------------|------|----------|
| `low` | 不可直接信任 | 仅作为线索，必须外部验证 |
| `medium` | 需要验证 | 可参考，但需交叉验证 |
| `high` | 可直接使用 | 公开来源/监管文件 |

## 使用方法

### 1. 创建项目目录
```
inputs/
└── upadacitinib_ra_2026/
```

### 2. 放入文件并创建清单
```
inputs/upadacitinib_ra_2026/
├── _manifest.yaml
├── abbvie_investor_deck.pdf
├── rinvoq_phase3_data.xlsx
└── competitor_landscape.pptx
```

### 3. 启动分析时引用
```
用户: 分析 inputs/upadacitinib_ra_2026/ 目录下的资料，
      评估 Upadacitinib 在 RA 的竞争格局
```

### 4. Claude 处理流程
1. 读取 `_manifest.yaml` 了解文件清单
2. 按 trust_level 决定如何使用各文件
3. 对 low trust 文件进行外部验证
4. 在报告中标注数据来源和可信度

## 注意事项

1. **不要直接信任卖方材料** - 所有 seller_material 必须外部验证
2. **保留原始文件** - 不要修改输入文件
3. **清单必填** - 没有 _manifest.yaml 的目录不会被处理
4. **敏感信息** - inputs/ 已加入 .gitignore，不会提交到版本控制
