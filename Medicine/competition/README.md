# Competition Intelligence Factory
# 医药投研竞争情报系统

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Updated](https://img.shields.io/badge/updated-2026--01--28-green)

## 项目简介

基于 Claude Code 的医药投研竞争情报系统，专为 License-in 买方设计。

**核心功能**：
- 竞争格局全量扫描（不接受"代表性竞品"）
- 临床数据多源验证
- 指标校准（动态调整收集清单）
- 投委会（IC）材料自动生成

---

## 系统架构 (v2.0)

```
┌─────────────────────────────────────────────────────────────────┐
│                Competition Intelligence Factory                  │
├─────────────────────────────────────────────────────────────────┤
│  STATE 1      →    STATE 2    →    STATE 3     →    STATE 4    │
│  Calibrate         Harvest         Benchmark        Output      │
│  (校准)            (收集)          (对标)           (输出)      │
├─────────────────────────────────────────────────────────────────┤
│  knowledge_vault/  ←  规则约束 + 方法论 + 案例库                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 状态机流程 (4 步)

| STATE | 名称 | 作用 | 输出 |
|-------|------|------|------|
| 1 | Calibrate | 范围锁定 + 指标校准 + 卖方回避分析 | 数据收集清单 |
| 2 | Harvest | 数据收集 + 标准化 | JSON + Markdown |
| 3 | Benchmark | 疗效/安全性对标 + 竞争定位 | 对标报告 |
| 4 | Output | IC 报告 + QA 检查 | 最终报告 |

---

## 目录结构

```
competition/
├── prompts/                    # 状态机提示词（核心）
│   ├── 00_system_os.md        # 母系统定义
│   ├── 10_state1_calibrate.md # STATE 1: 校准
│   ├── 20_state2_harvest.md   # STATE 2: 收集
│   ├── 30_state3_benchmark.md # STATE 3: 对标
│   ├── 40_state4_output.md    # STATE 4: 输出
│   ├── factory/               # 工厂模板
│   └── v1/                    # 旧版归档
│
├── knowledge_vault/            # 知识库
│   ├── rules/                 # 硬规则
│   ├── playbooks/             # 方法论
│   ├── cases/                 # 案例库
│   ├── query_packs/           # 查询包
│   ├── templates/             # 输出模板
│   ├── datasets/              # 参考数据
│   └── glossary/              # 术语表
│
├── inputs/                     # 输入文件
│   └── {project}/             # 按项目组织
│
├── outputs/                    # 输出文件
│   └── {project}/             # 按项目组织
│
├── CLAUDE.md                   # 项目配置
├── VERSION.yaml                # 版本控制
└── README.md                   # 本文件
```

---

## 使用方法

### 启动评估

```
用户: 帮我分析 TLL-018 在 RA 和 CSU 的竞争格局

Claude:
1. [STATE 1] 校准：确认范围 + 指标校准 + 卖方回避分析
2. [STATE 2] 收集：Excel 核对 + PubMed 验证
3. [STATE 3] 对标：疗效/安全性对比 + 竞争定位
4. [STATE 4] 输出：IC 报告 + QA 检查
```

### 指定状态执行

```
用户: 执行 STATE 2，收集 CSU BTK 抑制剂数据
```

---

## 核心原则

### 1. 买方怀疑主义
- 不信卖方材料
- 必须外部验证
- 识别卖方回避的数据

### 2. 证据分级

| 等级 | 来源 | 权重 |
|------|------|------|
| 高 | RCT + PMID 验证 | 1.0 |
| 中 | 会议摘要/Poster | 0.6 |
| 低 | 卖方材料 | 0.3 |

### 3. 指标校准
- 根据竞品天花板动态调整指标
- 竞品 ACR50 > 50% → 必须收集 ACR70
- 竞品 UAS7 改善 > -20 → 必须收集 UAS7=0

---

## 文件调用流程

```
用户输入
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 1: Calibrate                                               │
│ ├── 读取: prompts/10_state1_calibrate.md                        │
│ ├── 参考: knowledge_vault/playbooks/                            │
│ └── 输出: 数据收集清单 + 卖方追问清单                            │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 2: Harvest                                                 │
│ ├── 读取: prompts/20_state2_harvest.md                          │
│ ├── 工具: WebSearch, WebFetch, Playwright                       │
│ └── 输出: {asset}_state2_data.json + .md                        │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 3: Benchmark                                               │
│ ├── 读取: prompts/30_state3_benchmark.md                        │
│ ├── 规则: knowledge_vault/rules/clinical_evidence_rules.yaml    │
│ └── 输出: {asset}_state3_benchmark.md                           │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────────────┐
│ STATE 4: Output                                                  │
│ ├── 读取: prompts/40_state4_output.md                           │
│ ├── 模板: knowledge_vault/templates/ic_memo_template.md         │
│ └── 输出: ic_report_{asset}_{date}.md + qa_signoff.md           │
└─────────────────────────────────────────────────────────────────┘
    │
    ▼
最终输出: outputs/{project}/
```

---

## 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 2.0.0 | 2026-01-28 | 重构状态机: 7 步 → 4 步 |
| 1.5.0 | 2026-01-28 | 新增指标校准、MCP 工具集成 |
| 1.0.0 | 2026-01-27 | 初始版本 |

---

## 注意事项

1. **执行模式**: 每个 STATE 完成后暂停确认
2. **数据时效**: 临床试验数据需定期更新
3. **隐私安全**: `inputs/` 和 `outputs/` 已加入 `.gitignore`
