# 搜索类 API

## Brave Search API

英文搜索效果好。

```yaml
api_key: BSAbtxwZcJiexM-iOYmZ7eMLI4ykF7P
base_url: https://api.search.brave.com
订单号: 3234787970415936452
套餐: 030
备注: api设置成功后需要重启网关
```

**调用**：
```python
import requests
resp = requests.get('https://api.search.brave.com/res/v1/web/search',
    params={'q': '搜索内容', 'count': 5},
    headers={'X-Subscription-Token': 'BSAbtxwZcJiexM-iOYmZ7eMLI4ykF7P',
             'Accept': 'application/json'},
    proxies={'https': 'http://127.0.0.1:10808'})
for r in resp.json().get('web', {}).get('results', []):
    print(r['title'], r['url'])
```

## Tavily Search API

WebSearch 不可用时的备选方案。

```yaml
api_key: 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
base_url: https://api.tavily.com
```

**调用**（需通过 Python，curl 中文有编码问题）：
```python
import requests
resp = requests.post('https://api.tavily.com/search',
    json={'api_key':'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',
          'query':'搜索内容','max_results':5},
    proxies={'https':'socks5://127.0.0.1:10808'})
for r in resp.json().get('results',[]):
    print(r['title'], r['url'])
```

## SerpAPI

多引擎搜索 API（Google、Bing、百度等），适合搜索微信公众号和小红书内容。

```yaml
api_key: 43aff26e155bc2b89cbeb115b393f2a46fbae5baacb4f05d016f9648290c746b
base_url: https://serpapi.com
套餐: Free Plan (250次/月)
账号: theon.uestc@gmail.com
注意: 必须直连，不能走代理（代理会超时）
```

**调用**（不走代理）：
```python
import requests
resp = requests.get('https://serpapi.com/search', params={
    'api_key': '43aff...746b', 'engine': 'google',
    'q': 'site:mp.weixin.qq.com 关键词',
    'num': 5, 'hl': 'zh-cn', 'gl': 'cn'}, timeout=30)
for r in resp.json().get('organic_results', []):
    print(r['title'], r['link'])
```

**常用 site 限定**：
- 微信公众号：`site:mp.weixin.qq.com 关键词`
- 小红书：`site:xiaohongshu.com 关键词`
- 知乎：`site:zhihu.com 关键词`
