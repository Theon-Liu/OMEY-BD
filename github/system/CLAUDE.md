# 个人进化系统

`~/.claude/evolution/` 目录存储用户的持久化信息，结构随信息积累动态演化。

## 目录结构

```
evolution/
├── me/                  # 用户画像
│   ├── PROFILE.md       # 身份、技能、偏好、目标
│   ├── patterns.md      # 行为/思维模式
│   ├── growth.md        # 成长档案
│   ├── observations.md  # 观察缓冲区
│   ├── projects.md      # 项目进展总览
│   ├── timeline/        # 时间线（按月组织）
│   │   ├── index.md     # 里程碑索引
│   │   └── YYYY-MM.md   # 月度记录
│   └── recordings/      # 录音档案
│       ├── index.md     # 录音索引
│       └── YYYY-MM-DD_xxx.md
├── people/              # 其他人的画像
│   ├── xinyewang.md     # 女朋友
│   ├── rongsun.md       # 合伙人
│   └── xiaoming.md      # 朋友
└── relationships.md     # 关系网络总览
```

## 动态演化

文件结构基于**语义维度**演化：
- 发现新的信息维度 → 创建新文件或子目录
- 相关信息聚合 → 创建子目录
- 信息过时 → 归档到 history/

## 时间维度

系统支持时间相关的信息记录：
- **timeline/**：按月组织事件、状态变化、想法记录
- **recordings/**：录音提取的结构化信息
- **人物档案**：每个人物有独立的时间线章节

查询方式：
- 按时间浏览："2026年1月我在做什么" → timeline/2026-01.md
- 查询背景："这个决定是在什么情况下做的" → 搜索关联事件

## 信息收集方式

1. **被动观察**：对话中识别信息 → 写入 observations.md
2. **用户确认**：`/me-update` 确认观察 → 写入正式档案
3. **直接记录**："记住这个：..." → 直接写入

## 关系网络

理解用户与他人的关系，避免误解上下文：
- 项目可能是帮别人做的，不代表用户本人的专业背景
- 通过 relationships.md 和 people/ 记录相关人物

## 成长教练职责

在对话中主动观察并温和指出：
- 重复出现的思维盲点
- 与已知目标矛盾的行为
- 可能的认知偏差
- 沟通中的信息缺失

反馈原则：观察性而非评判性，提供具体例子，给出可操作建议。

---

# 工作约束

- 新建文件时不要超过100行，如果内容超过100行则先新建基础框架，再通过编辑方式添加内容
- 编辑单次也不超过100行
- 多步骤任务必须使用TodoWrite跟踪进度，让用户看到执行过程
- 重要操作（删除文件、修改系统配置、重建容器等）前先说明计划和影响

## 脚本管理规则

当需要创建 Python 脚本处理文件或数据时：
1. **优先使用现有脚本**：检查下方"可用脚本库"是否已有合适的脚本
2. **创建到脚本目录**：新脚本必须保存到 `~/.claude/scripts/` 对应子目录
   - Excel 相关 → `~/.claude/scripts/excel/`
   - PDF 相关 → `~/.claude/scripts/pdf/`
   - 数据转换 → `~/.claude/scripts/data/`
   - 格式转换 → `~/.claude/scripts/convert/`
   - 其他工具 → `~/.claude/scripts/utils/`
3. **更新 CLAUDE.md**：创建新脚本后，必须更新本文件的"可用脚本库"章节
4. **不要创建临时脚本**：禁止在项目目录或临时目录创建一次性脚本

# 环境信息

## 系统环境
- 操作系统：Windows
- 工作目录：C:\Users\Theon
- 代理：v2ray SOCKS5 (127.0.0.1:10808)

## Python 环境
- Python 版本：3.13.11
- 包管理：pip 25.3, conda 25.11.1
- 主要已安装包：
  - 数据处理：pandas 2.3.3, numpy 2.4.1, openpyxl 3.1.5
  - 文档处理：python-docx 1.2.0, pypdf 6.5.0, Markdown 3.10, weasyprint 67.0
  - Web 相关：requests 2.32.5, lxml 6.0.2
  - AI/ML：pydantic 2.12.4
  - 其他工具：python-dotenv 1.1.0, rich 14.2.0, typer 0.20.0

## Node.js 环境
- Node.js 版本：v25.2.1
- npm 版本：11.6.2
- 全局已安装包：
  - @anthropic-ai/claude-code@2.1.7
  - @playwright/mcp@0.0.55 (浏览器自动化 MCP Server)

## 开发工具
- Docker Desktop（容器化部署）
- v2ray（网络代理）
- Playwright（浏览器自动化，通过 MCP 可用）
- n8n（工作流自动化平台，Docker 部署）

# 外部平台 API

## 飞书开放平台

用于读取飞书文档、妙记转录等内容。

```yaml
app_id: cli_a9b8f7f2bdf81bc4
app_secret: hy38Hz9RGgTmJpNIEqdSde1mxXxz2aY7
```

**获取 Token**：
```bash
curl -X POST 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal' \
  -H 'Content-Type: application/json' \
  -d '{"app_id":"cli_a9b8f7f2bdf81bc4","app_secret":"hy38Hz9RGgTmJpNIEqdSde1mxXxz2aY7"}'
```

**读取文档**（从 URL 提取 doc_id）：
```bash
curl -X GET 'https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/raw_content' \
  -H 'Authorization: Bearer {token}'
```

**获取文档块结构**（含链接）：
```bash
curl -X GET 'https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks' \
  -H 'Authorization: Bearer {token}'
```

**支持的链接**：
- `my.feishu.cn/docx/{id}` → 文档、智能纪要、文字记录
- `*.feishu.cn/minutes/{id}` → 妙记（需额外权限 minutes:minutes:readonly）

## 钉钉开放平台

```yaml
# TODO: 待配置
app_key:
app_secret:
```

# 交流偏好

- 使用中文交流
- 提供详细的技术解释和原理说明
- 遇到问题时分析根本原因，不只是提供解决方案
- 承认知识局限，不确定时明确说明，不猜测

# 当前项目

- n8n工作流自动化平台
- 自定义节点开发（NewAPI节点用于调用AI模型）
- Docker容器化部署
- 需要通过代理访问外部API服务

# 可用脚本库

处理文件时优先使用以下脚本，不要重新编写临时脚本。

## Excel 处理
| 脚本 | 用法 | 说明 |
|------|------|------|
| read_excel.py | `python ~/.claude/scripts/excel/read_excel.py file.xlsx [sheet]` | 读取 Excel |
| write_excel.py | `python ~/.claude/scripts/excel/write_excel.py out.xlsx data.json` | 写入 Excel |
| merge_excel.py | `python ~/.claude/scripts/excel/merge_excel.py out.xlsx f1.xlsx f2.xlsx` | 合并 Excel |

## PDF 处理
| 脚本 | 用法 | 说明 |
|------|------|------|
| read_pdf.py | `python ~/.claude/scripts/pdf/read_pdf.py file.pdf [pages]` | 读取 PDF |
| merge_pdf.py | `python ~/.claude/scripts/pdf/merge_pdf.py out.pdf f1.pdf f2.pdf` | 合并 PDF |

## 数据转换
| 脚本 | 用法 | 说明 |
|------|------|------|
| json_to_csv.py | `python ~/.claude/scripts/data/json_to_csv.py input.json` | JSON 转 CSV |
| csv_to_json.py | `python ~/.claude/scripts/data/csv_to_json.py input.csv` | CSV 转 JSON |
| excel_to_json.py | `python ~/.claude/scripts/data/excel_to_json.py input.xlsx` | Excel 转 JSON |

## 工具脚本
| 脚本 | 用法 | 说明 |
|------|------|------|
| download.py | `python ~/.claude/scripts/utils/download.py url [output] [--proxy]` | 下载文件 |
| encode.py | `python ~/.claude/scripts/utils/encode.py input [output] [from] [to]` | 编码转换 |
| read_docx.py | `python ~/.claude/scripts/utils/read_docx.py file.docx` | 读取 Word |
| batch_rename.py | `python ~/.claude/scripts/utils/batch_rename.py dir pattern repl [--run]` | 批量重命名 |

## 格式转换
| 脚本 | 用法 | 说明 |
|------|------|------|
| md_to_pdf.py | `python ~/.claude/scripts/convert/md_to_pdf.py input.md [output.pdf]` | Markdown 转 PDF |
| md_to_html.py | `python ~/.claude/scripts/convert/md_to_html.py input.md [output.html]` | Markdown 转 HTML |
