---
name: images
description: 当用户说"/images"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot
argument-hint: <url> [download]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

提取网页中的所有图片。

## 执行步骤

### 1. 访问页面

使用 Playwright 打开目标页面。

### 2. 提取图片

获取所有 img 标签：
- src 属性
- alt 属性
- 尺寸信息

### 3. 分类整理

按类型分类：
- 内容图片
- 图标/Logo
- 背景图片

### 4. 下载（可选）

如果指定 download 参数，下载所有图片。

## 输出格式

```
## 图片提取: $URL

### 统计
- 总图片数: X
- 内容图片: X
- 图标: X

### 图片列表
| 序号 | Alt | URL | 尺寸 |
|------|-----|-----|------|

### 下载
[如果指定 download，显示下载结果]
```

## 示例

- `/images https://xxx` - 列出所有图片
- `/images https://xxx download` - 下载所有图片
