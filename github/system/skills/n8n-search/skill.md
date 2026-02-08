---
name: n8n-search
description: 当用户说"/n8n-search"时使用此技能
allowed-tools: WebSearch, WebFetch(*), Bash(npm search:*)
argument-hint: <keyword>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

在 npm 和 GitHub 搜索 n8n 社区节点。

## 执行步骤

### 1. npm 搜索

```bash
npm search n8n-nodes-$ARGUMENTS --json 2>/dev/null | head -50
```

或搜索：
```bash
npm search "n8n-nodes $ARGUMENTS" --json 2>/dev/null | head -50
```

### 2. GitHub 搜索

使用 WebSearch 搜索：
- "n8n-nodes-$ARGUMENTS site:github.com"
- "n8n community node $ARGUMENTS"

### 3. 官方社区节点列表

访问 n8n 社区节点页面获取信息：
- https://www.npmjs.com/search?q=n8n-nodes

### 4. 整理结果

提取每个节点的：
- 包名
- 描述
- 版本
- 周下载量
- 最后更新
- GitHub 地址
- Stars 数量

## 输出格式

```
## n8n 社区节点搜索: $ARGUMENTS

### npm 包
| 包名 | 描述 | 版本 | 周下载 | 更新时间 |
|------|------|------|--------|----------|

### GitHub 仓库
| 仓库 | 描述 | Stars | 语言 |
|------|------|-------|------|

### 推荐
[最相关的节点推荐和安装说明]

### 安装方式
npm install n8n-nodes-xxx
# 或在 n8n 设置中安装社区节点
```

## 示例

- `/n8n-search openai` - 搜索 OpenAI 相关节点
- `/n8n-search wechat` - 搜索微信相关节点
- `/n8n-search database` - 搜索数据库相关节点
