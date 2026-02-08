---
name: screenshot
description: 当用户说"/screenshot"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_take_screenshot
argument-hint: <url> [filename]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

对指定网页进行截图。

## 执行步骤

### 1. 解析参数

- URL: 要截图的网址
- filename (可选): 保存文件名，默认 screenshot-{timestamp}.png

### 2. 访问页面

使用 Playwright 打开页面，等待加载完成。

### 3. 截图

支持选项：
- 全页面截图（fullPage: true）
- 可视区域截图
- 指定元素截图

### 4. 保存文件

保存到当前目录或指定路径。

## 输出格式

```
## 截图完成

### 信息
- URL: $URL
- 文件: [filename]
- 尺寸: WxH
- 大小: X KB

### 预览
[截图文件路径]
```

## 示例

- `/screenshot https://example.com` - 默认截图
- `/screenshot https://example.com myshot.png` - 指定文件名
