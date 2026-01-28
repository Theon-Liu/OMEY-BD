# 医药管线评估系统 - 工具使用手册

> 本手册供 Claude 在执行医药管线评估任务时参考，包含所有可用工具的使用方法和最佳实践。

---

## 一、自定义 Skills (技能)

### 核心工作流技能

#### /pipeline-eval - 管线评估工作流
**触发方式**: 用户要求评估管线、进行尽调、分析药品时自动触发，或手动调用
**功能**: 执行完整的 6 阶段管线评估流程
**使用示例**:
```
/pipeline-eval TLL-018 IL-17A 类风湿关节炎 Phase 2
```

### 数据采集技能

#### /clinical-search - 临床试验搜索
**功能**: 从 ClinicalTrials.gov 获取临床试验数据
**参数**: [药品名/靶点] [适应症] [阶段]
**使用示例**:
```
/clinical-search Secukinumab "Rheumatoid Arthritis" "Phase 3"
```
**输出**: 结构化的临床试验列表，包含 NCT 编号、状态、入组人数等

#### /pubmed-search - 文献检索
**功能**: 从 PubMed 检索医学文献
**参数**: [关键词]
**使用示例**:
```
/pubmed-search "IL-17A inhibitor rheumatoid arthritis clinical trial"
```
**输出**: 文献列表，包含 PMID、标题、摘要、证据等级

### 分析技能

#### /competitor-scan - 竞争格局扫描
**功能**: 识别和分析竞品管线
**参数**: [靶点/机制] [适应症]
**使用示例**:
```
/competitor-scan IL-17A "Rheumatoid Arthritis"
```
**输出**: 竞品全景表、威胁等级评估、差异化分析

#### /data-normalize - 数据标准化
**功能**: 将采集的数据标准化为统一格式
**参数**: [数据文件/目录]
**使用示例**:
```
/data-normalize outputs/TLL-018/raw_data/
```
**输出**: 标准化的 JSON/Markdown 格式数据

### 输出技能

#### /ic-report - 投委会报告生成
**功能**: 生成正式的投资决策报告
**参数**: [管线名称]
**触发方式**: 仅手动调用 (disable-model-invocation: true)
**使用示例**:
```
/ic-report TLL-018
```
**输出**: 完整的投委会报告，保存至 outputs/[管线名称]/

---

## 二、自定义 Subagents (子代理)

### clinical-researcher - 临床数据研究员
**功能**: 专门从公开数据库获取和分析临床数据
**预加载技能**: clinical-search, pubmed-search, data-normalize
**适用场景**: 需要大量数据采集时，使用子代理并行工作
**调用方式**:
```
使用 Task 工具，指定 subagent_type: "clinical-researcher"
```

### competitor-analyst - 竞争格局分析师
**功能**: 识别和分析竞品管线，评估竞争威胁
**预加载技能**: competitor-scan, clinical-search
**适用场景**: 需要深入竞争分析时
**调用方式**:
```
使用 Task 工具，指定 subagent_type: "competitor-analyst"
```

---

## 三、MCP 工具 (Playwright 浏览器)

### 页面导航
```
mcp__playwright__browser_navigate
- 参数: url (目标网址)
- 用途: 访问 ClinicalTrials.gov, PubMed, FDA 等网站
```

### 页面快照
```
mcp__playwright__browser_snapshot
- 用途: 获取页面结构，提取数据
- 返回: 页面元素的可访问性树
```

### 点击操作
```
mcp__playwright__browser_click
- 参数: ref (元素引用), element (元素描述)
- 用途: 点击搜索按钮、翻页、展开详情
```

### 输入文本
```
mcp__playwright__browser_type
- 参数: ref, text, submit (是否提交)
- 用途: 在搜索框输入关键词
```

### 截图
```
mcp__playwright__browser_take_screenshot
- 参数: filename, fullPage
- 用途: 保存页面证据
```

### 关闭浏览器
```
mcp__playwright__browser_close
- 用途: 完成操作后关闭浏览器
```

---

## 四、内置 Skills

| Skill | 功能 | 使用场景 |
|-------|------|---------|
| `/fetch` | 获取网页内容 | 抓取特定 URL 的内容 |
| `/crawl` | 爬取多页面 | 批量获取网站数据 |
| `/screenshot` | 网页截图 | 保存页面证据 |
| `/web` | 网络搜索 | 搜索最新信息 |
| `/extract` | 提取元素 | 提取页面特定内容 |
| `/table` | 提取表格 | 获取结构化表格数据 |
| `/links` | 提取链接 | 获取页面所有链接 |
| `/github` | GitHub 搜索 | 搜索代码和仓库 |

---

## 五、内置工具

### WebSearch - 网络搜索
```
用途: 搜索最新信息、新闻、研究进展
参数: query (搜索词)
注意: 搜索失败时使用 Playwright 作为备选
```

### WebFetch - 网页抓取
```
用途: 直接获取已知 URL 的内容
参数: url, prompt
已授权域名: clinicaltrials.gov, pubmed.ncbi.nlm.nih.gov, ncbi.nlm.nih.gov 等
```

### Read/Write/Edit - 文件操作
```
Read: 读取文件内容
Write: 创建新文件
Edit: 编辑现有文件
```

### Grep/Glob - 搜索工具
```
Grep: 在文件中搜索内容
Glob: 按模式查找文件
```

### Task - 子代理任务
```
用途: 启动子代理执行复杂任务
subagent_type: Explore, Plan, general-purpose, Bash,
               clinical-researcher, competitor-analyst
```

---

## 六、Hooks (自动触发)

### SessionStart Hook
**触发时机**: 会话开始时
**功能**: 自动加载知识库上下文
**效果**: 加载 knowledge_vault 中的规则和方法论

### PostToolUse Hook (Write)
**触发时机**: Write 工具执行后
**功能**: 验证输出文件格式
**检查项**: 数据来源标注、时间戳、JSON 格式

### Stop Hook
**触发时机**: Claude 完成响应时
**功能**: 检查任务完成度
**效果**: 确保管线评估的每个 STATE 都完成所有步骤

---

## 七、Plugins (插件)

### pharma-dd-plugin - 医药尽调工具集

**位置**: `.claude/plugins/pharma-dd-plugin/`

**包含内容**:
- Skills: pipeline-eval, clinical-search, pubmed-search, competitor-scan
- Hooks: 数据来源记录、输出验证

**插件 Hooks**:

| Hook | 触发时机 | 功能 |
|------|---------|------|
| PreToolUse (WebFetch) | 访问网页前 | 记录数据来源 URL |
| PreToolUse (browser_navigate) | 浏览器导航前 | 记录访问 URL |
| PostToolUse (Write) | 写入文件后 | 验证输出格式 |

**数据来源日志**:
- 位置: `outputs/data_sources/source_log.jsonl`
- 格式: JSON Lines，每行包含 timestamp, tool, url, session_id

**使用方式**: 插件自动加载，无需手动调用

---

## 八、工作流最佳实践

### 管线评估标准流程

1. **启动评估**
   ```
   /pipeline-eval [管线名称] [靶点] [适应症] [阶段]
   ```

2. **数据采集** (STATE 2)
   - 使用 `/clinical-search` 获取临床试验
   - 使用 `/pubmed-search` 获取文献
   - 使用 Playwright 访问监管网站

3. **竞争分析** (STATE 4)
   - 使用 `/competitor-scan` 扫描竞品
   - 或启动 competitor-analyst 子代理

4. **生成报告** (STATE 5)
   ```
   /ic-report [管线名称]
   ```

### 数据采集备选方案

当主要工具失败时，按以下顺序尝试：

1. **WebSearch 失败** → 使用 Playwright 直接访问
2. **Playwright 失败** → 使用 WebFetch 抓取
3. **WebFetch 失败** → 告知用户，请求手动提供

### 数据质量要求

所有输出必须包含：
- 数据来源 URL
- 获取时间
- 可信度等级 (high/medium/low/unverified)

---

## 九、常用命令速查

| 任务 | 命令 |
|------|------|
| 启动管线评估 | `/pipeline-eval [参数]` |
| 搜索临床试验 | `/clinical-search [参数]` |
| 检索文献 | `/pubmed-search [参数]` |
| 扫描竞品 | `/competitor-scan [参数]` |
| 标准化数据 | `/data-normalize [参数]` |
| 生成报告 | `/ic-report [参数]` |
| 访问网页 | `mcp__playwright__browser_navigate` |
| 获取页面结构 | `mcp__playwright__browser_snapshot` |
| 网络搜索 | `WebSearch` |
| 抓取网页 | `WebFetch` |

---

*手册版本: 1.1.0 | 更新时间: 2026-01-28*
