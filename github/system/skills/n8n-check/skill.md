---
name: n8n-check
description: 当用户说"/n8n-check"时使用此技能
allowed-tools: Bash(docker logs:*), Bash(docker ps:*), Read, Glob, Grep
argument-hint: [node-name]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

检查 n8n 自定义节点的错误，包括代码问题、配置问题和运行时错误。

## 执行步骤

### 1. 检查 n8n 容器状态

```bash
docker ps -a | grep n8n
```

### 2. 查看 n8n 容器日志（最近 100 行）

```bash
docker logs --tail 100 n8n 2>&1
```

### 3. 如果指定了节点名称，搜索相关错误

在日志中搜索与 $ARGUMENTS 相关的错误信息。

### 4. 检查自定义节点代码（如果存在）

查找项目中的 n8n 节点文件：
- `*.node.ts` - 节点主文件
- `*.credentials.ts` - 凭证文件
- `package.json` - 节点包配置

### 5. 常见错误检查清单

| 错误类型 | 检查项 |
|----------|--------|
| 导入错误 | import 语句是否正确 |
| 类型错误 | INodeType 接口实现是否完整 |
| 配置错误 | displayName, name, group 是否定义 |
| 凭证错误 | credentials 配置是否匹配 |
| 执行错误 | execute 方法是否正确返回 |

## 输出格式

```
## n8n 节点检查报告

### 容器状态
- 状态: 运行中/已停止
- 容器ID: xxx

### 错误日志
[最近的错误信息]

### 代码问题
[发现的代码问题列表]

### 建议修复
[具体的修复建议]
```
