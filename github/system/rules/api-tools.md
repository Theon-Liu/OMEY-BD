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

## Server酱（微信推送）

用于长任务完成后推送通知到微信，避免一直盯屏幕。

```yaml
sendkey: SCT313594TWQMn2HIFhPLpTm4YYwwKLWUP
api_url: https://sctapi.ftqq.com/{sendkey}.send
官网: https://sct.ftqq.com/
```

**推送调用**：
```bash
python ~/.claude/scripts/utils/notify.py "标题" "详细内容(支持Markdown)"
```
