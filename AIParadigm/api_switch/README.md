# LLM API 网关部署文档

## 架构概览

```
用户请求 → Nginx (OpenResty) → New-API → 上游 API (lvis.lol / fucheers.top)
                ↓
         Prompt 日志记录
```

## 服务器信息

| 项目 | 值 |
|------|-----|
| 服务器 | 阿里云日本（国际型） |
| IP | `47.79.33.94` |
| 系统 | Alibaba Cloud Linux 3 |
| 配置 | 2C1G |
| SSH 密码 | `SmqLivb662606,` |

## 访问地址

| 页面 | URL |
|------|-----|
| **API 调用地址** | `http://47.79.33.94/v1` |
| **New-API 管理面板** | http://47.79.33.94 |
| **模型-渠道管理视图** | http://47.79.33.94/admin/model-channels |

## 认证信息

### New-API 管理面板
- 用户名：`root`
- 密码：`SmqLivb662606`

### API Key
- `sk-eff152cbc8d4456bf0aa56d5c29a8f85b9da3c2a3408ce65`

## 渠道配置

### lvis.lol（优先级 1）

| 渠道名 | API Key |
|--------|--------|
| qianqian | `sk-VpOGjiBH5FgPheAuFmIT0dB5DxT4hq8unejzETxdYyoLziJR` |
| liubo | `sk-Pw7UlptMR6rUkSL1QcggG3jOczVTEG2h0GWqYXt2B0zOxA7y` |
| xinren | `sk-IfnzOGi3hQrGRDvHSaijWLk1z7myrCF7mznAzqjrZ4AwdEGG` |
| daili4 | `sk-UQetHkUyUN5s9kUoMOqnjWqEFEvp6ubVkUJk1k3fsU8ecBEE` |
| accident | `sk-jdn3Adop8dPygZ7KhkPeIz3gwHOIoNf4DmbbDqSOQGww4u7d` |
| geren | `sk-WOD22e2eD1TRdw6WBkLYndoWyXVCS3ekklPlNB5kOc4aDUup` |

**支持模型**：
- gpt-3.5-turbo, gpt-4o, gpt-4o-mini, gpt-5-mini, gpt-5.2-codex, gpt-5.3-codex
- claude-haiku-4-5-20251001, claude-opus-4-5-20251101, claude-opus-4-6, claude-opus-4-6-20260130
- claude-sonnet-4-5-20250929, claude-sonnet-4-6, claude-sonnet-4-6-20260217
- deepseek-chat, DeepSeek-R1

**价格**（$/1M tokens）：
| 模型 | 输入 | 输出 |
|------|------|------|
| gpt-3.5-turbo | 免费 | 免费 |
| gpt-4o | $0 | $0.001 |
| gpt-4o-mini | $0 | $0.001 |
| claude-haiku-4-5 | $0.8 | $4 |
| claude-opus-4-5/4-6 | $5 | $25 |
| claude-opus-4-6-20260130 | $75 | $375 |
| claude-sonnet-4-5/4-6 | $3 | $15 |
| deepseek-chat | 免费 | 免费 |
| DeepSeek-R1 | 免费 | 免费 |

### fucheers.top（优先级 2，备用）

| 渠道名 | API Key |
|--------|--------|
| beixuan1 | `sk-f4U5vjrVeuHmfTJB9IS6uFNkA5rVdSUcTu4m7olMSK1USgvU` |
| beixuan2 | `sk-73w7x6uCYfkbrqWpSjXs5kBCq78SRfNX2AsRrvuWUV7rBxPZ` |

**支持模型**：
- claude-haiku-4-5-20251001
- claude-opus-4-5-20251101, claude-opus-4-5-20251101-thinking
- claude-opus-4-6
- claude-sonnet-4-5-20250929, claude-sonnet-4-5-20250929-thinking
- claude-sonnet-4-6, claude-sonnet-4-6-thinking

**价格**（$/1M tokens）：
| 模型 | 输入 | 输出 |
|------|------|------|
| claude-haiku-4-5 | $1 | $5 |
| claude-opus-4-5/4-6 | $5 | $25 |
| claude-sonnet-4-5/4-6 | $3 | $15 |

## 路由策略

- **优先级**：lvis.lol (1) > fucheers.top (2)
- **权重**：同优先级渠道按权重负载均衡
- **故障转移**：渠道失败自动切换到下一优先级

## 服务器目录结构

```
/opt/llm-gateway/
├── docker-compose.yml     # Docker 编排
├── nginx/
│   └── nginx.conf         # Nginx 配置
├── data/
│   └── one-api.db         # SQLite 数据库
├── logs/
│   └── llm_prompts.log    # Prompt 日志（JSON）
└── admin/
    ├── model-channels.html # 管理页面
    └── api.py              # 管理 API
```

## 日志格式

`/opt/llm-gateway/logs/llm_prompts.log`

```json
{
  "time": "2026-02-27T09:04:45+00:00",
  "ip": "188.253.124.96",
  "uri": "/v1/chat/completions",
  "status": "200",
  "key": "Bearer sk-xxx",
  "body": {
    "model": "gpt-4o-mini",
    "messages": [{"role": "user", "content": "say hi"}],
    "max_tokens": 10
  }
}
```

## 使用示例

### Python

```python
from openai import OpenAI

client = OpenAI(
    api_key="sk-eff152cbc8d4456bf0aa56d5c29a8f85b9da3c2a3408ce65",
    base_url="http://47.79.33.94/v1"
)

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "你好"}]
)
print(response.choices[0].message.content)
```

### cURL

```bash
curl http://47.79.33.94/v1/chat/completions \
  -H "Authorization: Bearer sk-eff152cbc8d4456bf0aa56d5c29a8f85b9da3c2a3408ce65" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-4o-mini","messages":[{"role":"user","content":"hi"}]}'
```

## 运维命令

```bash
# SSH 连接
ssh root@47.79.33.94

# 查看服务状态
cd /opt/llm-gateway && docker compose ps

# 重启服务
docker compose restart

# 查看 Prompt 日志
tail -f /opt/llm-gateway/logs/llm_prompts.log

# 查看 New-API 日志
docker logs -f new-api

# 重启管理 API
pkill -f api.py && nohup python3 /opt/llm-gateway/admin/api.py > /opt/llm-gateway/admin/api.log 2>&1 &
```

## 数据库操作

```bash
# 查看渠道
sqlite3 /opt/llm-gateway/data/one-api.db "SELECT id, name, base_url, priority FROM channels;"

# 查看令牌
sqlite3 /opt/llm-gateway/data/one-api.db "SELECT id, key, name FROM tokens;"

# 查看模型-渠道映射
sqlite3 /opt/llm-gateway/data/one-api.db "SELECT model, channel_id, priority FROM abilities LIMIT 20;"
```

## 注意事项

1. **服务器内存**：只有 896MB，无法在服务器上从源码构建 New-API
2. **管理 API**：需要保持 `api.py` 进程运行才能访问 `/admin/model-channels`
3. **日志轮转**：需要配置 logrotate 防止日志撑爆磁盘
4. **HTTPS**：生产环境建议配置 SSL 证书

## 更新日期

2026-02-27
