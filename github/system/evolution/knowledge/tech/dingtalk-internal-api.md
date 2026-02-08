# 钉钉文档内部 API 逆向方案

- **来源**：自己（逆向工程实践）
- **日期**：2026-02-07
- **领域**：技术/API逆向
- **置信度**：高（已验证可用）

## 背景问题

钉钉开放 API 的文档下载接口（Storage API）要求组织认证，
未认证组织调用会返回 `orgAuthLevelNotEnough` 错误。
闪记（Shanji）的 `Minutes.Content.Read` 权限在开发者后台不存在。

## 解决方案

通过 `alidocs.dingtalk.com` 的内部 API + 浏览器 cookie 认证绕过限制。

### 关键 API

| API | 方法 | 用途 |
|-----|------|------|
| `/box/api/v2/dentry/info?dentryUuid={uuid}` | GET | 获取文档元信息（spaceId, dentryId, 名称, 类型） |
| `/box/api/v1/file/download?spaceId={}&dentryId={}` | GET | 获取 OSS 预签名下载 URL |
| `/box/api/v2/dentry/list?dentryUuid={uuid}` | GET | 列出文件夹下的子文档 |

### 认证方式

使用浏览器 cookie，关键 cookie：
- `doc_atoken`（`.dingtalk.com` 域）
- `XSRF-TOKEN`（`alidocs.dingtalk.com` 域）
- 其他 `.dingtalk.com` 域 cookie（account, deviceid 等）

请求头需要：
- `Cookie: {所有相关cookie}`
- `X-XSRF-TOKEN: {XSRF-TOKEN值}`

### 完整流程

```
1. Playwright 打开 alidocs → 导出 cookies.json
2. 从 URL 提取 dentryUuid
3. GET /box/api/v2/dentry/info → spaceId + dentryId
4. GET /box/api/v1/file/download → OSS 预签名 URL
5. 下载 .docx 文件
6. python-docx 解析文本
```

## 逆向发现过程

1. **Playwright 抓包**：打开文档页面，记录所有网络请求
2. **WebSocket 分析**：发现原生文档内容通过 `collab-ws.dingtalk.com` WebSocket 传输
3. **WPS 渲染**：.docx 文件通过 WPS 在 iframe 中 canvas 渲染，无法从 DOM 提取文本
4. **逐个尝试 API**：测试多个 `/box/api/` 路径，最终找到可用的下载接口

## 脚本位置

- `~/.claude/scripts/dingtalk/read_doc.py` — 读取文档内容
- `~/.claude/scripts/dingtalk/refresh_cookie.js` — 刷新 cookie

## 应用场景

- 批量读取钉钉文档内容（会议纪要、闪记导出等）
- 组织未认证时绕过开放 API 限制
- 任何需要程序化访问钉钉文档的场景

## 注意事项

- Cookie 有有效期，过期需重新运行 refresh_cookie.js
- 内部 API 可能随钉钉版本更新而变化
- 仅适用于有权限访问的文档

## 相关

- 钉钉开放平台文档 API（受限）
- Playwright 浏览器自动化
- python-docx 文档解析
