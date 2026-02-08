---
name: deploy
description: 当用户说"/deploy"时使用此技能
allowed-tools: Bash(ssh:*), Bash(scp:*), Bash(rsync:*)
argument-hint: <environment>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

将项目部署到指定环境的服务器。

## 执行步骤

### 1. 确认部署环境

- `prod` / `production` - 生产环境
- `staging` - 预发布环境
- `dev` - 开发环境

### 2. 检查部署配置

查找项目中的部署配置文件：
- `deploy.sh`
- `docker-compose.yml`
- `.env.production`

### 3. 执行部署

根据项目类型执行相应的部署命令。

### 4. 验证部署

确认服务正常运行。

## 输出格式

```
## 部署报告

### 环境
- 目标: $ARGUMENTS
- 时间: [时间戳]

### 部署步骤
1. [步骤1] ✓
2. [步骤2] ✓

### 结果
- 状态: 成功/失败
- 服务地址: [URL]
```

## 注意

部署前请确认：
- 代码已提交
- 测试已通过
- 配置文件正确
