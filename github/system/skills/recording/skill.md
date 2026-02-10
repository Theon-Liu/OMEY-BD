---
name: recording
description: 当用户说"处理录音"、"提取这个录音"、"分析会议记录"、"/recording"时使用此技能
---

# 处理录音转录

从录音链接或转录文本中提取信息，写入 Recording 项目和个人进化系统。

## 项目位置

- 录音项目：`D:\CladueProject\Recording\`
- 进化系统：`~/.claude/evolution/`
- API 凭证：`~/.claude/rules/api-credentials.md`

## 输入方式

用户可能提供：
1. **飞书链接**（`my.feishu.cn/docx/{id}`）→ 自动获取
2. **本地文件路径** → 直接读取
3. **直接粘贴文本** → 直接处理

用户通常会同时提供**说话人映射**（如"说话人1是me，说话人2是RongSun"）。
如果没提供，先读取转录内容，根据对话内容推测后向用户确认。

## 执行流程

### Step 1：获取转录内容

**飞书链接处理**：

```python
import requests, json, os

# 1. 获取 token（凭证见 rules/api-credentials.md）
resp = requests.post('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal',
    json={'app_id': APP_ID, 'app_secret': APP_SECRET})
token = resp.json()['tenant_access_token']

# 2. 从 URL 提取 doc_id（my.feishu.cn/docx/{doc_id}?...）
# 3. 读取文档内容
resp = requests.get(f'https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/raw_content',
    headers={'Authorization': f'Bearer {token}'})
content = resp.json()['data']['content']

# 4. 获取文档块（查找内嵌的"文字记录"链接）
resp = requests.get(f'https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks',
    headers={'Authorization': f'Bearer {token}'}, params={'page_size': 500})
# 在 blocks 中搜索 type=text 且包含 feishu.cn/docx/ 的链接
```

**Windows 编码注意**：API 返回的中文内容必须保存为 UTF-8 文件再用 Read 工具读取，不能直接在 Bash 输出中显示（GBK 编码问题）。

**文档结构**：飞书智能纪要通常包含 AI 摘要 + "文字记录"链接。摘要是 summary，文字记录是完整 transcript。两者都要获取。

### Step 2：保存原始文档

保存到 `raw_recording/YYYY-MM-DD_slug/`：
- `summary.md` — AI 摘要/纪要
- `transcript.md` — 完整转录文本

slug 命名规则：英文小写，用连字符，概括录音主题（如 `personal-career-sharing`、`ai-course-business-collab`）。

### Step 3：创建详细档案

创建 `archives/YYYY-MM-DD_slug.md`，包含：

```markdown
---
id: YYYY-MM-DD_slug
date: YYYY-MM-DD
duration: ~Xm
participants: [person1, person2]
type: 闲聊/业务讨论/咨询
tags: [tag1, tag2]
last_updated: YYYY-MM-DD
---

# 标题

## 背景
一段话说明录音背景

## 对话结构
按时间/主题分阶段分析，每阶段包含：
- 阶段标题和时间范围
- 关键内容摘要
- 重要发言归属（谁说的什么）

## 关键信息提取
表格形式列出对用户有价值的信息

## 金句
原文摘录有价值的发言（标注说话人）
```

### Step 4：更新录音索引（recordings.md）

在 `D:\CladueProject\Recording\recordings.md` 对应月份下添加条目：

```yaml
id: YYYY-MM-DD_slug
date: YYYY-MM-DD
duration: ~Xm
status: processed
links:
  main: 原始链接
  transcript: 转录文档链接（如有）
  raw: raw_recording/YYYY-MM-DD_slug/
  detail: archives/YYYY-MM-DD_slug.md
speaker_map:
  说话人 1: person_id
  说话人 2: person_id
extracted:
  knowledge: N
  people: N
  timeline: N
  actions: N
```

后面跟：**背景**（一句话）、**关键结论**（3-5条）、**行动项**、详细档案链接。

### Step 5：更新 Evolution 人物档案

对录音中提到的每个人物（`~/.claude/evolution/people/`）：
- 补充新信息（职业经历、观点、背景）
- 更新时间线表格
- 新人物需先创建档案，再更新 `relationships.md`

### Step 6：更新用户档案

- `me/PROFILE.md` — 近期经历中添加事件
- `me/observations.md` — 不确定的信息写入待确认区
- `me/patterns.md` — 如发现新的思维/行为模式
- `me/growth.md` — 如有新的局限性/进步/洞察

### Step 7：更新时间线

- `me/timeline/YYYY-MM.md` — 添加事件（不存在则创建）
- `me/timeline/index.md` — 如首次出现该月份，添加索引

### Step 8：更新录音索引

- `me/recordings/index.md` — 添加条目，更新总数

### Step 9：提取知识条目

从录音中提取 AI 不知道的行业 know-how，写入 `knowledge/[domain]/`：
- 每个知识点一个文件，遵循知识条目模板
- 更新 `knowledge/index.md`
- 运行向量索引：`python ~/.claude/scripts/knowledge/knowledge_db.py index`

### Step 10：核对检查清单

完整检查清单见 `D:\CladueProject\Recording\CLAUDE.md` 的"处理完成检查清单"。
逐项核对，向用户展示完成状态。

## 质量标准

**应该提取**：
- AI 训练数据中没有的行业经验、操作方法、判断标准
- 人物背景、职业经历、观点（写入对应 people 档案）
- 用户的决策、状态变化、重要事件
- 他人对用户的反馈和建议（写入 growth.md）
- 行动项和承诺

**不应该提取**：
- 通用知识（AI 已经知道的）
- 纯闲聊无信息量的内容
- 用户明确说是假的/不准确的信息

**不确定的信息**：写入 `observations.md` 待确认区，不直接写入正式档案。

## 常见问题

| 问题 | 解决 |
|------|------|
| Bash 输出中文乱码 | 保存为 UTF-8 文件，用 Read 工具读取 |
| 飞书妙记链接（`*.feishu.cn/minutes/`） | 需额外权限，目前不可用，提示用户用 docx 链接 |
| 文档中找不到转录链接 | 用 blocks API 搜索内嵌链接 |
| 向量索引超时 | 不阻塞流程，提示用户手动运行 |
| 新人物不在 recordings.md 常用说话人中 | 先创建 people 档案，再添加到常用说话人表 |

## 说话人映射

`recordings.md` 顶部维护常用说话人表。新人物处理流程：
1. 在 `~/.claude/evolution/people/` 创建档案
2. 在 `relationships.md` 添加关系条目
3. 在 `recordings.md` 常用说话人表添加（如果会反复出现）
