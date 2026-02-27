# 工具类 API

## Firecrawl

云端渲染引擎，可抓取 SPA 页面并返回 Markdown。适用于公开页面，需登录的页面无法获取。

```yaml
api_key: fc-18fcc80c61d649e7b9b5bd0bc8f78c9b
base_url: https://api.firecrawl.dev
来源: 淘宝购买，2026-02-08 验证可用
```

**抓取调用**：
```python
import requests
resp = requests.post('https://api.firecrawl.dev/v1/scrape',
    json={'url': '目标URL', 'formats': ['markdown']},
    headers={'Authorization': 'Bearer fc-18fcc80c61d649e7b9b5bd0bc8f78c9b',
             'Content-Type': 'application/json'},
    proxies={'https': 'http://127.0.0.1:10808'},
    timeout=60)
print(resp.json()['data']['markdown'])
```

**适用场景**：WebFetch 无法获取的 SPA 页面（JS 渲染内容）
**不适用**：需要登录的页面（如钉钉文档、飞书文档）

## 飞书 Webhook（通知推送）

替代 Server酱，用于 Claude Code 任务完成、等待确认等场景的飞书推送通知。免费，无次数限制。

```yaml
webhook_url: https://open.feishu.cn/open-apis/bot/v2/hook/53a28478-5579-40fd-ad39-63a2c3a4bb00
群名: Agent 协作
验证: 2026-02-26 可用
```

**已集成到 hooks**：`~/.claude/hooks/notify_hook.py` 自动触发，无需手动调用。

**手动调用**：
```python
import requests, json
requests.post(
    'https://open.feishu.cn/open-apis/bot/v2/hook/4adbb4b8-509f-4809-8389-dfa91efc23d7',
    json={'msg_type': 'text',
          'content': json.dumps({'text': '消息内容'})})
```

## Server酱（微信推送）[已弃用]

已被飞书 Webhook 替代。

```yaml
sendkey: SCT313594TWQMn2HIFhPLpTm4YYwwKLWUP
api_url: https://sctapi.ftqq.com/{sendkey}.send
```
