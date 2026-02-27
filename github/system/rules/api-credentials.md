# 外部平台 API 凭证

## 飞书开放平台

### 应用1：文档读取
用于读取飞书文档、妙记转录等内容。

```yaml
app_id: cli_a9b8f7f2bdf81bc4
app_secret: hy38Hz9RGgTmJpNIEqdSde1mxXxz2aY7
```

### 应用2：多维表格读写
用于读写飞书多维表格（bitable）。2026-02-10 验证可用。

```yaml
app_id: cli_a903d3c1d0719bc2
app_secret: TnVYLyEhHrPwp6l1uK5YHhwjj5dcYGMS
```

**已验证可访问的多维表格**：
- 鸥美达人采集表（scraper）：`Q5Uhbc3HWaM2WRsnHofcYJ2Pnlb`（table_id: `tblghRO1MA0zatgz`）
- 友望达人采集表（youwang）：`VgFVbKTQ1aIxsHsZTLNclydAnGg`（table_id: `tbly6TXUAJWaNQhN`）

**获取 Token**：
```bash
curl -X POST 'https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal' \
  -H 'Content-Type: application/json' \
  -d '{"app_id":"cli_a9b8f7f2bdf81bc4","app_secret":"hy38Hz9RGgTmJpNIEqdSde1mxXxz2aY7"}'
```

**读取文档**（从 URL 提取 doc_id）：
```bash
curl -X GET 'https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/raw_content' \
  -H 'Authorization: Bearer {token}'
```

**获取文档块结构**（含链接）：
```bash
curl -X GET 'https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks' \
  -H 'Authorization: Bearer {token}'
```

**支持的链接**：
- `my.feishu.cn/docx/{id}` → 文档、智能纪要、文字记录
- `*.feishu.cn/minutes/{id}` → 妙记（需额外权限 minutes:minutes:readonly）

## 钉钉开放平台

用于读取钉钉文档、闪记转录等内容。

```yaml
corp_id: dingcfaab78c68151252f2c783f7214b6d69
app_key (Client ID): dinglrcpzlowhyafk9sr
app_secret (Client Secret): DULTMfrYUllffRabHUCwQUMabrn82BGsn1aUufW_FVGD1nkXl9df609L2KpqfSjq
app_id: 4af52e77-09d4-441a-85a9-73a2a055ff05
agent_id: 4251673339
组织: 宁波智颍科技有限公司
```

**获取 Token**：
```python
import requests
resp = requests.post('https://api.dingtalk.com/v1.0/oauth2/accessToken',
    json={'appKey': 'dinglrcpzlowhyafk9sr',
          'appSecret': 'DULTMfrYUllffRabHUCwQUMabrn82BGsn1aUufW_FVGD1nkXl9df609L2KpqfSjq'})
token = resp.json()['accessToken']  # 有效期 7200 秒
```

**读取文档**（需开通 Document.Workspace.Read 等权限）：
```python
headers = {'x-acs-dingtalk-access-token': token}
requests.get('https://api.dingtalk.com/v1.0/doc/workspaces',
    headers=headers, params={'operatorId': userId})
```

**待开通权限**：需在开发者后台 → 应用 → 权限管理中搜索"知识库"/"文档"确认实际 scope 名称

## 友望数据（youwant.cn）

直播带货榜达人数据平台，用于 dermina 项目达人采集。

```yaml
phone: "13764558487"
password: "yzj123456"
网址: https://www.youwant.cn
```

> 搜索类 API（Brave、Tavily、SerpAPI）见 `rules/api-search.md`
> 工具类 API（Firecrawl、Server酱）见 `rules/api-tools.md`

## 阿里云 ECS

审批服务、云端 Agent 部署。

```yaml
IP: 106.14.38.162
用户: openclaw
密码: SmqLivb662606
用途: approval-server (9800)、云端 Agent
```

**SSH 连接**：
```bash
ssh openclaw@106.14.38.162
```

**审批服务管理**：
```bash
ssh openclaw@106.14.38.162
cd ~/approval-server
pkill -f approval_server.py
nohup python3 approval_server.py > server.log 2>&1 &
```

## Mac Mini

OpenClaw 平台，24/7 Agent 中枢。与 Windows 开发机同一局域网。

```yaml
IP: 192.168.110.34
用户: theon
用途: OpenClaw 平台、飞书 IM 交互、浏览器自动化
```

**SSH 连接**：
```bash
ssh theon@192.168.110.34
export PATH=/opt/homebrew/bin:$PATH  # SSH 环境需手动加 homebrew PATH
```
