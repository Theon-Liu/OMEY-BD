---
name: npm
description: 当用户说"/npm"时使用此技能
allowed-tools: WebSearch, WebFetch(*)
argument-hint: <package-name>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

查询 npm 包的详细信息。

## 执行步骤

### 1. 搜索包信息

搜索 "npm $ARGUMENTS package"。

### 2. 获取 npm 页面

访问 https://www.npmjs.com/package/$ARGUMENTS

### 3. 提取信息

- 包名和描述
- 最新版本
- 周下载量
- 依赖数量
- 最后更新时间
- GitHub 仓库
- 安装命令

## 输出格式

```
## npm 包: $ARGUMENTS

### 基本信息
| 项目 | 值 |
|------|-----|
| 版本 | vX.X.X |
| 周下载 | X |
| 更新时间 | YYYY-MM-DD |
| 许可证 | MIT |

### 描述
[包描述]

### 安装
npm install $ARGUMENTS

### 使用示例
[基本用法]

### 链接
- npm: https://www.npmjs.com/package/$ARGUMENTS
- GitHub: [仓库地址]
```

## 示例

- `/npm playwright` - 查询 playwright 包
- `/npm @anthropic-ai/sdk` - 查询 Anthropic SDK
