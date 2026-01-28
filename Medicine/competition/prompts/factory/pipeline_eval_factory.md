# Pipeline Evaluation Factory
# 管线评估工厂 v1.0

## 工厂定义

这是一个状态机驱动的管线评估系统，用于生成投委会级别的分析报告。

---

## STATE 1: 需求收集

### 必填输入
```yaml
pipeline:
  name: ""           # 管线名称
  target: ""         # 靶点
  indication: ""     # 适应症
  phase: ""          # 开发阶段
  sponsor: ""        # 申办方

evaluation:
  purpose: ""        # 评估用途（投委会/初筛/深度DD）
  region: ""         # 区域（中国/全球/特定市场）

materials:
  - type: ""         # 材料类型（PPT/PDF/公告）
    source: ""       # 来源
```

### 输出
- 确认理解的任务范围
- 识别信息缺口
- 提出澄清问题

---

## STATE 2: 生产执行

### 2.1 竞争格局扫描
```yaml
数据源:
  - ClinicalTrials.gov: Phase 2/3 全量扫描
  - PubMed: 近3年文献
  - 公司公告: 竞品进展

输出:
  - 全赛道管线列表
  - 机制分类
  - 时间线对比
  - First mover 验证
```

### 2.2 Sponsor 尽调
```yaml
检查项:
  - 融资历史
  - BD 历史
  - 监管记录
  - 核心团队

风险标记:
  - 单资产公司
  - 无 out-license 经验
  - 频繁转型
```

### 2.3 临床数据验证
```yaml
原则:
  - 不信卖方 PPT
  - 必须公开数据 double check

权重:
  RCT + Registry: 高
  同行评审论文: 中高
  Poster: 低
  卖方 Deck: 最低
```

### 输出
- 竞争格局报告
- Sponsor DD 报告
- 临床数据验证报告

---

## STATE 3: 质量门禁（红队审稿）

### 审查维度
1. **数据完整性**: 是否有遗漏的关键竞品？
2. **逻辑一致性**: 结论是否有数据支撑？
3. **风险识别**: 是否遗漏重大风险？
4. **买方视角**: 是否过于乐观？

### 门禁条件
```yaml
block_if:
  - no_external_validation: true
  - no_competition_scan: true
  - no_sponsor_dd: true
  - unresolved_red_flags: true
```

### 输出
- 审稿意见
- 修订建议
- 通过/不通过决定

---

## STATE 4: 模板升级与资产沉淀

### 沉淀内容
1. **新增规则**: 本次发现的行业 know-how
2. **案例归档**: 项目复盘到 case_studies/
3. **数据更新**: 管线快照到 datasets/
4. **模板优化**: 改进输出模板

### 输出
- 更新的规则文件
- 归档的案例文件
- 升级的模板版本

---

## 使用方式

```
用户: 使用 Pipeline Evaluation Factory

管线名称: TLL-018
靶点: JAK1/TYK2
适应症: RA, CSU
阶段: Phase 3
材料来源: [附件]
评估用途: 投委会
```

系统将按 STATE 1 → 2 → 3 → 4 顺序执行。
