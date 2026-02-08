---
name: n8n-node
description: 当用户说"/n8n-node"时使用此技能
allowed-tools: Write, Read, Bash(mkdir:*)
argument-hint: <NodeName>
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

创建 n8n 自定义节点的基础模板代码。

## 执行步骤

### 1. 解析节点名称

将 $ARGUMENTS 转换为：
- 类名: `${NodeName}` (PascalCase)
- 文件名: `${NodeName}.node.ts`
- 显示名: `${Node Name}` (带空格)

### 2. 创建目录结构

```
nodes/${NodeName}/
├── ${NodeName}.node.ts
├── ${NodeName}.node.json
└── ${NodeName}Icon.svg
```

### 3. 生成节点代码模板

包含：
- INodeType 接口实现
- description 配置
- execute 方法
- 基本属性定义

### 4. 生成凭证模板（可选）

```
credentials/${NodeName}Api.credentials.ts
```

## 输出格式

```
## 节点创建成功

### 生成的文件
- nodes/${NodeName}/${NodeName}.node.ts
- nodes/${NodeName}/${NodeName}.node.json

### 下一步
1. 编辑节点属性
2. 实现 execute 方法
3. 添加到 package.json
4. 重新构建并测试
```

## 节点模板

```typescript
import { IExecuteFunctions, INodeType, INodeTypeDescription } from 'n8n-workflow';

export class ${NodeName} implements INodeType {
  description: INodeTypeDescription = {
    displayName: '${Node Name}',
    name: '${nodeName}',
    group: ['transform'],
    version: 1,
    description: '${Node Name} node',
    defaults: { name: '${Node Name}' },
    inputs: ['main'],
    outputs: ['main'],
    properties: [
      // 在此添加属性
    ],
  };

  async execute(this: IExecuteFunctions) {
    const items = this.getInputData();
    // 实现逻辑
    return [items];
  }
}
```
