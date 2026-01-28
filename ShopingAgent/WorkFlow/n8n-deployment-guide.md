# n8n 公网服务器部署指南

## 目录

1. [概述](#概述)
2. [服务器准备](#服务器准备)
3. [Docker 部署](#docker-部署)
4. [Nginx 反向代理](#nginx-反向代理)
5. [SSL 证书配置](#ssl-证书配置)
6. [安全配置](#安全配置)
7. [维护与备份](#维护与备份)
8. [常见问题](#常见问题)

---

## 概述

n8n 是一个开源的工作流自动化平台，部署到公网服务器可以实现：
- 接收外部 Webhook 触发
- 远程访问和管理工作流
- 与第三方服务集成

**部署架构：**
```
用户 → Nginx(SSL/反向代理) → n8n(Docker) → 数据库(SQLite/PostgreSQL)
```

---

## 服务器准备

### 最低配置要求

| 项目 | 最低配置 | 推荐配置 |
|------|----------|----------|
| CPU | 1核 | 2核+ |
| 内存 | 1GB | 2GB+ |
| 硬盘 | 20GB | 50GB+ |
| 系统 | Ubuntu 20.04+ / CentOS 7+ | Ubuntu 22.04 |

### 安装 Docker

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# 安装 Docker Compose
sudo apt install docker-compose-plugin

# 验证安装
docker --version
docker compose version
```

### 开放端口

```bash
# 防火墙配置 (Ubuntu UFW)
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

---

## Docker 部署

### 创建目录结构

```bash
mkdir -p ~/n8n/{data,files}
cd ~/n8n
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  n8n:
    image: n8nio/n8n:latest
    container_name: n8n
    restart: always
    ports:
      - "5678:5678"
    environment:
      - N8N_HOST=${N8N_HOST}
      - N8N_PORT=5678
      - N8N_PROTOCOL=https
      - WEBHOOK_URL=https://${N8N_HOST}/
      - GENERIC_TIMEZONE=Asia/Shanghai
      - TZ=Asia/Shanghai
    volumes:
      - ./data:/home/node/.n8n
      - ./files:/files
```

### .env 环境变量文件

```bash
# 创建 .env 文件
cat > .env << 'EOF'
N8N_HOST=your-domain.com
N8N_BASIC_AUTH_ACTIVE=true
N8N_BASIC_AUTH_USER=admin
N8N_BASIC_AUTH_PASSWORD=your-secure-password
EOF
```

### 启动服务

```bash
docker compose up -d

# 查看日志
docker compose logs -f n8n
```

---

## Nginx 反向代理

### 安装 Nginx

```bash
sudo apt update
sudo apt install nginx -y
```

### 配置文件

```bash
sudo nano /etc/nginx/sites-available/n8n
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5678;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
        proxy_cache off;
        chunked_transfer_encoding off;
    }
}
```

### 启用配置

```bash
sudo ln -s /etc/nginx/sites-available/n8n /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## SSL 证书配置

### 使用 Certbot (Let's Encrypt)

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx -y

# 申请证书（自动配置 Nginx）
sudo certbot --nginx -d your-domain.com

# 自动续期测试
sudo certbot renew --dry-run
```

### 证书自动续期

```bash
# Certbot 会自动添加定时任务，可通过以下命令查看
sudo systemctl status certbot.timer
```

---

## 安全配置

### 1. 启用基本认证

在 `docker-compose.yml` 的 environment 中添加：

```yaml
environment:
  - N8N_BASIC_AUTH_ACTIVE=true
  - N8N_BASIC_AUTH_USER=admin
  - N8N_BASIC_AUTH_PASSWORD=your-secure-password
```

### 2. 限制 IP 访问（可选）

在 Nginx 配置中添加：

```nginx
# 只允许特定 IP 访问
allow 1.2.3.4;
deny all;
```

### 3. 禁用公开注册

```yaml
environment:
  - N8N_USER_MANAGEMENT_DISABLED=true
```

### 4. 配置 Webhook 安全

```yaml
environment:
  - N8N_ENDPOINT_WEBHOOK=webhook
  - N8N_ENDPOINT_WEBHOOK_TEST=webhook-test
```

---

## 维护与备份

### 数据备份

```bash
#!/bin/bash
# backup.sh - n8n 数据备份脚本

BACKUP_DIR="/backup/n8n"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
cd ~/n8n

# 停止服务
docker compose stop

# 备份数据
tar -czvf $BACKUP_DIR/n8n_backup_$DATE.tar.gz data/

# 启动服务
docker compose start

# 保留最近 7 天备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

### 更新 n8n

```bash
cd ~/n8n
docker compose pull
docker compose up -d
```

### 查看日志

```bash
docker compose logs -f --tail 100 n8n
```

---

## 常见问题

### Q1: Webhook 无法接收请求

**原因：** WEBHOOK_URL 配置错误或 Nginx 未正确转发

**解决：**
```yaml
# 确保 docker-compose.yml 中配置正确
environment:
  - WEBHOOK_URL=https://your-domain.com/
```

### Q2: 502 Bad Gateway

**原因：** n8n 容器未启动或端口映射错误

**解决：**
```bash
# 检查容器状态
docker ps -a

# 查看日志
docker compose logs n8n
```

### Q3: SSL 证书问题

**原因：** 证书过期或配置错误

**解决：**
```bash
# 手动续期
sudo certbot renew

# 检查证书状态
sudo certbot certificates
```

### Q4: 内存不足

**解决：** 添加 swap 空间
```bash
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

---

## 完整部署清单

- [ ] 服务器准备完成
- [ ] Docker 安装完成
- [ ] 域名解析配置完成
- [ ] n8n Docker 容器启动
- [ ] Nginx 反向代理配置
- [ ] SSL 证书申请成功
- [ ] 安全认证配置
- [ ] 备份策略设置
- [ ] 测试 Webhook 功能

---

*文档生成时间：2026-01-24*