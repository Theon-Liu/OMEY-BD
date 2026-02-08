---
name: form
description: 当用户说"/form"时使用此技能
allowed-tools: mcp__playwright__browser_navigate, mcp__playwright__browser_snapshot, mcp__playwright__browser_fill_form, mcp__playwright__browser_click
argument-hint: <url> [form-data]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

自动填写网页表单。

## 执行步骤

### 1. 访问页面

使用 Playwright 打开目标页面。

### 2. 识别表单

获取页面快照，识别表单字段：
- 文本输入框
- 密码框
- 下拉选择
- 复选框
- 单选按钮

### 3. 填写表单

根据提供的数据或交互式询问填写字段。

### 4. 提交（可选）

确认后提交表单。

## 输出格式

```
## 表单填写: $URL

### 识别的字段
| 字段名 | 类型 | 必填 |
|--------|------|------|

### 填写状态
| 字段 | 值 | 状态 |
|------|-----|------|

### 操作
- [ ] 提交表单
```

## 示例

- `/form https://xxx/login` - 识别登录表单
- `/form https://xxx/search keyword=test` - 填写搜索表单
