---
name: download
description: 当用户说"/download"时使用此技能
allowed-tools: Bash(curl:*), Bash(wget:*)
argument-hint: <url> [filename]
disable-model-invocation: true
---

## 参数

用户输入: $ARGUMENTS

## 任务

下载指定 URL 的文件或资源。

## 执行步骤

### 1. 解析参数

- URL: 文件地址
- filename (可选): 保存文件名

### 2. 检测文件类型

根据 URL 或 Content-Type 判断文件类型。

### 3. 下载文件

```bash
# 使用代理下载
curl -x http://127.0.0.1:10808 -L -o "$filename" "$URL"
```

### 4. 验证下载

检查文件大小和完整性。

## 输出格式

```
## 下载完成

### 文件信息
- URL: $URL
- 文件名: [filename]
- 大小: X MB
- 类型: [mime-type]

### 保存位置
[完整路径]
```

## 支持的文件类型

- 文档: PDF, DOC, DOCX, XLS, XLSX
- 图片: PNG, JPG, GIF, SVG
- 压缩包: ZIP, TAR, GZ
- 其他: JSON, XML, CSV

## 示例

- `/download https://xxx/file.pdf` - 下载 PDF
- `/download https://xxx/data.json mydata.json` - 指定文件名
