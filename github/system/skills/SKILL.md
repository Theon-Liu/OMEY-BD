# Skills 技能库

所有 skill 统一存放在 `~/.claude/skills/` 下，每个 skill 一个目录，包含 `skill.md`。

## 格式说明

```yaml
---
name: skill-name
description: 当用户说"/skill-name"时使用此技能
allowed-tools: Bash(git:*), ...  # 可选
argument-hint: <参数说明>         # 可选
disable-model-invocation: true   # true=仅手动触发，false=允许自动调用
---

[skill 正文内容]
```

## 个人进化系统 (6)

| Skill | 说明 |
|-------|------|
| knowledge | 管理个人知识库 |
| me-init | 初始化个人档案 |
| me-reflect | 周/月总结与自我反思 |
| me-show | 显示个人档案 |
| me-update | 更新个人信息 |
| recording | 处理录音/会议记录 |

## 搜索与网页 (8)

| Skill | 说明 |
|-------|------|
| api | 查询 API 文档 |
| crawl | 爬取网站多个页面 |
| fetch | 获取网页内容（支持受限网站） |
| research | 深度调研，调用全部搜索能力矩阵（WebSearch+SerpAPI+Brave+Tavily+Firecrawl），多源并行+交叉验证 |
| search | 搜索项目代码 |
| web | 搜索网页信息 |
| links | 提取页面所有链接 |
| images | 提取页面图片 |

## 浏览器自动化 (5)

| Skill | 说明 |
|-------|------|
| click | 模拟点击操作 |
| extract | 提取页面特定元素 |
| form | 自动填写表单 |
| screenshot | 网页截图 |
| table | 提取网页表格数据 |

## GitHub (5)

| Skill | 说明 |
|-------|------|
| gh-pr | 创建 Pull Request |
| gh-push | 快速提交并推送 |
| gh-status | 查看仓库状态 |
| gh-sync | 同步本地与远程仓库 |
| github | 搜索 GitHub 仓库和 Issues |

## Docker & 部署 (5)

| Skill | 说明 |
|-------|------|
| deploy | 部署项目到服务器 |
| docker-status | 查看 Docker 容器状态 |
| logs | 查看 Docker 容器日志 |
| restart | 重启 Docker 容器 |
| monitor | 监控页面变化 |

## n8n 工作流 (8)

| Skill | 说明 |
|-------|------|
| n8n-backup | 备份 n8n 数据和工作流 |
| n8n-check | 检查 n8n 节点错误 |
| n8n-cred | 管理 n8n 凭证配置 |
| n8n-env | 查看 n8n 环境变量 |
| n8n-logs | 查看 n8n 日志 |
| n8n-node | 创建自定义节点模板 |
| n8n-search | 搜索社区节点 |
| n8n-update | 更新 n8n 版本 |
| n8n-workflow | 导出/导入工作流 |

## 开发工具 (9)

| Skill | 说明 |
|-------|------|
| clean | 清理临时文件和缓存 |
| ecosystem-scan | 扫描 AI 工具生态动态，对比现有能力，给出升级建议 |
| deps | 检查项目依赖更新 |
| download | 下载文件或资源 |
| env | 显示当前环境配置 |
| error | 搜索错误解决方案 |
| npm | 搜索 npm 包信息 |
| todo | 扫描代码中的 TODO |
