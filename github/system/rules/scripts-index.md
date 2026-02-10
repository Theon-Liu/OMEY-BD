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
| notify.py | `python ~/.claude/scripts/utils/notify.py "标题" ["内容"]` | 微信推送通知 |

## 格式转换
| 脚本 | 用法 | 说明 |
|------|------|------|
| md_to_pdf.py | `python ~/.claude/scripts/convert/md_to_pdf.py input.md [output.pdf]` | Markdown 转 PDF |
| md_to_html.py | `python ~/.claude/scripts/convert/md_to_html.py input.md [output.html]` | Markdown 转 HTML |

## 知识库
| 脚本 | 用法 | 说明 |
|------|------|------|
| knowledge_db.py | `python ~/.claude/scripts/knowledge/knowledge_db.py index` | 建立/更新向量索引 |
| knowledge_db.py | `python ~/.claude/scripts/knowledge/knowledge_db.py search <query>` | 语义搜索知识库 |
| knowledge_db.py | `python ~/.claude/scripts/knowledge/knowledge_db.py reindex` | 清空并重建索引 |

## 钉钉文档
| 脚本 | 用法 | 说明 |
|------|------|------|
| read_doc.py | `python ~/.claude/scripts/dingtalk/read_doc.py <URL或UUID> [--raw] [--save out.txt]` | 读取钉钉文档内容（内部API+cookie认证） |
| refresh_cookie.js | `node ~/.claude/scripts/dingtalk/refresh_cookie.js` | 刷新钉钉 alidocs cookie |

## Hooks（自动触发）
| 脚本 | 触发事件 | 说明 |
|------|---------|------|
| session_start.py | SessionStart | 记录会话开始时间戳 |
| notify_hook.py | Stop / PostToolUseFailure | 长任务完成或 API 错误时推送微信通知 |
