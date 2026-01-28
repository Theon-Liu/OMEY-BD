# Changelog
# 版本更新日志

## [1.5.0] - 2026-01-28

### 新增功能

#### MCP 工具集成
- **Memory MCP**: 跨会话知识图谱支持
  - 存储药物、试验、公司实体
  - 建立竞争关系、靶点关系
  - 适用于 STATE 0, 4, 5

- **Sequential Thinking MCP**: 复杂推理支持
  - 多维度竞品分析
  - 投资决策推理链
  - 适用于 STATE 1.5, 4, 5
  - 触发条件：竞品 >3 个或维度 >3 个，或卖方回避模式复杂

- **SQLite MCP**: 结构化数据存储
  - 药物主表、临床试验表
  - 终点数据表、评估记录表
  - 适用于 STATE 2, 3

- **Fetch MCP**: WebFetch 备选方案
  - 兼容模式运行
  - 作为数据获取降级策略的一部分

#### 工具可用性检查机制
- 使用前自动检测工具状态
- 不可用时自动切换备选方案
- 用户通知机制

#### STATE 与工具映射
- 明确每个 STATE 的必需/可选工具
- 定义触发条件和降级策略
- **新增 STATE 1.5 (Endpoint Calibration)** 工具配置：
  - WebSearch/WebFetch/Playwright 用于查询指南和竞品数据
  - Sequential Thinking 用于卖方回避分析推理

### 改进

#### 数据获取降级策略 (v1.0.0 已有，本版本完善)
- WebSearch → WebFetch → MCP Playwright → 人工获取
- 增加详细的日志记录格式
- 增加常用医学数据源 URL 模板

#### MCP Playwright 故障处理
- Chrome 会话冲突自动解决
- 浏览器未安装自动安装
- **新增**: 人机验证处理流程
  - 自动检测 Cloudflare、reCAPTCHA 等验证
  - 提示用户手动完成验证
  - 验证后继续执行任务

### 兼容性说明

| 工具 | 状态 | 备选方案 |
|------|------|----------|
| Memory | 可选 | 本地 markdown 文件 |
| Sequential Thinking | 可选 | 标准推理流程 |
| SQLite | 可选 | JSON/CSV 文件 |
| Fetch | 可选 | WebFetch |

### 文件变更

| 文件 | 变更类型 | 说明 |
|------|----------|------|
| `prompts/00_system_os.md` | 修改 | 版本升级至 1.5.0，新增 MCP 工具配置 |
| `docs/CHANGELOG.md` | 新建 | 版本更新日志 |

---

## [1.0.0] - 2026-01-27

### 初始版本

- Competition Intelligence Factory OS 基础框架
- 状态机定义 (STATE 0-5 + QA)
- 核心模块：Analyst, Evidence_Controller, Financial_Modeler, IC_Editor
- 知识库结构
- 质量原则
- 数据获取降级策略
- MCP Playwright 故障处理
- MCP 会话冲突处理
