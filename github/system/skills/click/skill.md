---
name: click
description: 当用户说"/click"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, mcp__playwright__browser_click
argument-hint: <url> <element>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

在网页上模拟点击操作。

## 执行步骤

### 1. 访问页面

使用 Playwright 打开目标页面。

### 2. 获取页面快照

识别可点击元素及其 ref。

### 3. 定位元素

根据描述找到目标元素：
- 按钮文字
- 链接文字
- CSS 选择器
- 元素 ref

### 4. 执行点击

点击目标元素，等待页面响应。

### 5. 返回结果

显示点击后的页面状态。

## 输出格式

```
## 点击操作: $URL

### 目标元素
- 描述: $element
- 类型: button/link/...

### 操作结果
- 状态: 成功/失败
- 页面变化: [描述]

### 当前页面
- URL: [新URL]
- 标题: [新标题]
```

## 示例

- `/click https://xxx "登录按钮"` - 点击登录按钮
- `/click https://xxx "下一页"` - 点击下一页
