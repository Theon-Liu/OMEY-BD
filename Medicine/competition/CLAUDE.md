# 医药投研系统 (Pharma Research OS)

## 项目简介

基于 Claude + MCP 的医药管线评估系统，专为 License-in 买方决策设计。

## 系统架构

```
pharma_dd_system/
├── config/                 # 配置文件
├── knowledge_vault/        # RAG 知识库
│   ├── rules/             # 硬规则（系统护栏）
│   ├── playbooks/         # 行业方法论
│   ├── cases/             # 项目复盘
│   ├── benchmarks/        # 对标基准
│   ├── datasets/          # 结构化数据
│   ├── templates/         # 输出模板
│   └── glossary/          # 术语表
├── prompts/               # Prompt 工厂
├── agents/                # Agent 定义
├── workflows/             # 工作流
└── outputs/               # 输出目录
```

## 核心原则

### 买方怀疑主义
- 不信卖方 narrative
- 不接受卖方定义的竞品集
- 必须用公开数据 double check

### 证据权重
| 来源 | 权重 |
|------|------|
| RCT + Registry | 高 |
| 同行评审论文 | 中高 |
| Poster | 低 |
| 卖方 Deck | 最低 |

### 投委会门禁
禁止提交 IC 的情况：
- 未完成外部数据验证
- 未完成竞争格局扫描
- 未完成 Sponsor DD

## 工作流状态机 (v2.0)

```
STATE 1: Calibrate（校准）→ STATE 2: Harvest（收集）→ STATE 3: Benchmark（对标）→ STATE 4: Output（输出）
```

### STATE 说明

| STATE | 名称 | 作用 | 输出 |
|-------|------|------|------|
| 1 | Calibrate | 范围锁定 + 指标校准 + 卖方回避分析 | 数据收集清单 |
| 2 | Harvest | 数据收集 + 标准化 | JSON + Markdown |
| 3 | Benchmark | 疗效/安全性对标 + 竞争定位 | 对标报告 |
| 4 | Output | IC 报告 + QA 检查 | 最终报告 |

### 执行模式规则 ⚠️ 重要

**默认模式: 逐步确认**

每个 STATE 完成后，**必须暂停并向用户确认**，等待以下指令之一：

1. **确认继续**: 用户说"继续"、"下一步"、"OK" → 执行下一个 STATE
2. **补充修改**: 用户提供补充信息或修改意见 → 修改当前 STATE 后重新确认
3. **自动执行**: 用户说"自动执行剩余步骤"、"全部自动" → 自动执行后续所有 STATE

**STATE 确认模板**:
```
## STATE X: [名称] 完成 ✓

### 本阶段输出
[关键输出摘要]

### 待确认项
- [ ] 项目1
- [ ] 项目2

### 下一步: STATE Y: [名称]
[下一阶段将执行的内容预览]

---
请确认是否继续，或提供补充/修改意见。
输入"自动执行剩余步骤"可跳过后续确认。
```

**禁止行为**:
- ❌ 未经确认自动执行多个 STATE
- ❌ 跳过 STATE 1 (Calibrate) 的确认
- ❌ 在用户未明确说"自动执行"前批量执行

## 数据源

- ClinicalTrials.gov（Playwright）
- PubMed（WebFetch）
- 医药魔方（需登录）

### 网络搜索失败备选方案 ⚠️

当 WebSearch 工具返回空结果或失败时，**必须**按以下顺序尝试备选方案：

1. **MCP Playwright 浏览器**
   - 使用 `mcp__playwright__browser_navigate` 直接访问目标网站
   - 适用于: ClinicalTrials.gov, PubMed, FDA, EMA 等公开数据库
   - 示例: 直接访问 https://clinicaltrials.gov/search?term=药品名

2. **WebFetch 直接抓取**
   - 使用 `WebFetch` 工具直接访问已知 URL
   - 适用于: 有明确 URL 的页面

3. **询问用户提供替代方案**
   - 告知用户搜索失败
   - 询问是否有其他数据来源或 URL
   - 询问是否需要手动搜索后提供结果

**禁止行为**:
- ❌ 搜索失败后直接跳过，不尝试备选方案
- ❌ 使用未经验证的估算数据而不标注来源
- ❌ 不告知用户搜索失败的情况

## 使用方式

### 启动管线评估
```
使用 Pipeline Evaluation Factory

管线名称: [名称]
靶点: [靶点]
适应症: [适应症]
阶段: [阶段]
评估用途: 投委会
```

### 启动竞争格局扫描
```
启动竞争格局扫描

适应症: [适应症]
机制范围: [机制]
阶段: Phase 2, Phase 3
```

## 知识库加载

启动时自动加载 `knowledge_vault/` 中的资产，优先级：
1. rules/ - 硬规则
2. playbooks/ - 方法论
3. cases/ - 历史案例
4. templates/ - 输出模板

## 开发规范

- 新增规则写入 `knowledge_vault/rules/`
- 方法论写入 `knowledge_vault/playbooks/`
- 项目复盘写入 `knowledge_vault/cases/`
- 输出模板写入 `knowledge_vault/templates/`

## 自动维护规则

### README.md 自动更新

当发生以下变更时，**必须自动更新 README.md**，无需用户提醒：

1. **目录结构变更**
   - 新增/删除/重命名目录
   - 新增/删除/重命名重要文件
   - 调整目录层级

2. **执行流程变更**
   - 状态机流程调整
   - 文件调用顺序变更
   - 新增/删除处理步骤

3. **规则变更**
   - 新增/修改 rules/*.yaml
   - 可信度规则调整
   - 质量门禁条件变更

4. **输入/输出规范变更**
   - inputs/ 目录结构调整
   - outputs/ 格式变更
   - manifest 格式变更

### 更新内容

README.md 中需要同步更新的章节：
- 目录结构详解
- 文件调用流程
- 各状态文件调用表
- 输入文件管理
- 使用方法

### 执行方式

变更完成后，立即读取 README.md 并更新相关章节，确保文档与实际结构一致。

## 版本管理规则

### 版本号格式

所有文件使用统一的版本号格式：
```
# @version x.y.z
# @updated YYYY-MM-DD
```

### 版本号规则

- **x (主版本)**: 重大架构变更、不兼容更新
- **y (次版本)**: 新增功能、新增文件
- **z (补丁版本)**: 修复、小调整

### 版本文件

`VERSION.yaml` 是版本控制中心，包含：
- 系统整体版本
- 各组件版本
- 变更历史 (changelog)

### 版本更新触发

当发生以下变更时，**必须更新版本号**：

1. **补丁版本 (z+1)**
   - 修复规则错误
   - 调整提示词措辞
   - 修复格式问题

2. **次版本 (y+1)**
   - 新增 STATE 或流程步骤
   - 新增规则文件
   - 新增适应症查询包

3. **主版本 (x+1)**
   - 状态机架构重构
   - 知识库结构重组
   - 不兼容的规则变更

### 更新流程

1. 修改相关文件的 `@version` 和 `@updated`
2. 更新 `VERSION.yaml` 中对应组件版本
3. 在 `VERSION.yaml` 的 changelog 添加记录
4. 更新 README.md 顶部的版本徽章
