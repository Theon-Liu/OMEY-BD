# 录音处理项目

本项目用于处理用户的录音链接，从飞书、钉钉等平台获取转录文本，提取结构化信息并写入个人进化系统。

## 项目用途

1. 接收用户提供的录音链接（飞书妙记、钉钉等）
2. 通过 API 获取转录文本
3. 按照 Evolution 系统设计提取信息
4. 更新到 `~/.claude/evolution/` 对应档案

## API 凭证

凭证统一存放在全局 `~/.claude/rules/api-credentials.md`，本项目不重复维护。

**支持的链接类型**：
| 平台 | 类型 | URL 格式 | 状态 |
|------|------|----------|------|
| 飞书 | 文档/智能纪要/文字记录 | `my.feishu.cn/docx/{id}` | ✅ 可用 |
| 飞书 | 妙记 | `*.feishu.cn/minutes/{id}` | ❌ 需额外权限 |
| 钉钉 | 闪记 | `shanji.dingtalk.com/app/transcribes/{id}` | ⏳ 待开通权限 |

## 工作流程

```
用户提供链接 → 解析链接类型 → 获取 Token → 读取内容 → 提取信息 → 确认写入 → 更新档案
```

## 文件结构

```
Recording/
├── CLAUDE.md       # 项目配置（API、规则）
├── README.md       # 项目说明
├── recordings.md   # 录音索引 + 摘要（快速浏览）
├── archives/       # 详细档案（深入了解）
│   └── YYYY-MM-DD_slug.md
└── raw_recording/  # 原始文档备份（从平台下载的原文）
    └── YYYY-MM-DD_slug/
        ├── transcript.md  # 转录全文
        ├── summary.md     # 纪要
        └── ...            # 其他相关文档
```

## 录音档案格式

采用**索引集中 + 详情分离**的混合方案：

- **recordings.md**：索引 + 摘要，用于快速浏览所有录音
- **archives/xxx.md**：详细档案，包含完整分析、原文摘录、准备材料等
- **raw_recording/xxx/**：原始文档备份，每条录音一个子目录，存放从平台下载的原文

### raw_recording 规则
- 目录名与 archives 保持一致：`YYYY-MM-DD_slug/`
- 文件命名约定：`transcript.md`（转录全文）、`summary.md`（纪要）、其他按内容命名
- recordings.md 的 `links.raw` 字段指向该目录
- 一条录音可有多个原始文件（转录、纪要、会议文档等）

### recordings.md 内容
- YAML 代码块：结构化元数据（日期、链接、说话人映射、状态）
- 背景：一句话说明
- 关键结论：3-5 条核心要点
- 行动项：待办事项
- 链接到详细档案

### archives/xxx.md 内容
- 完整背景说明
- 对话逻辑分析
- 逻辑漏洞拆解
- 准备材料（如谈判准备）
- 原文金句摘录

## 说话人映射

在每条录音的 `speaker_map` 中记录，值为 Evolution 人物 ID：
- `me` → 用户本人
- `rongsun` → 孙荣
- `xinyewang` → 王心叶
- `xiaoming` → 小明
- 新人物 → 先在 `evolution/people/` 创建档案

## 信息提取规则

按照 Evolution 系统设计，从录音中提取：

| 类型 | 说明 | 目标位置 |
|------|------|----------|
| 知识点 | 行业 know-how、专业经验 | `evolution/knowledge/` |
| 人物信息 | 他人背景、观点、建议 | `evolution/people/` |
| 用户相关 | 用户的想法、决定、反馈 | `evolution/me/` |
| 时间线事件 | 重要事件、里程碑 | `evolution/me/timeline/` |
| 行动项 | 待办事项 | 提示用户 |

## 使用方式

1. 用户在此项目中提供录音链接
2. Claude 自动识别链接类型并获取内容
3. 提取结构化信息并展示
4. 用户确认说话人身份和要写入的内容
5. 写入 Evolution 系统对应档案
