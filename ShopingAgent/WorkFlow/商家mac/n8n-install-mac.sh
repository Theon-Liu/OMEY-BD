#!/bin/bash

# n8n 工作流平台 - Mac 一键安装脚本
# 版本：v1.0
# 日期：2026-01-16

echo "=========================================="
echo "  n8n 工作流平台 - Mac 一键安装"
echo "=========================================="
echo ""

# 检查 Docker Desktop 是否安装
echo "[1/5] 检查 Docker Desktop..."
if ! command -v docker &> /dev/null; then
    echo "❌ 错误：未检测到 Docker Desktop"
    echo ""
    echo "请先安装 Docker Desktop for Mac："
    echo "1. 访问：https://www.docker.com/products/docker-desktop"
    echo "2. 下载 Mac 版本（根据您的芯片选择 Intel 或 Apple Silicon）"
    echo "3. 安装后重新运行此脚本"
    echo ""
    exit 1
fi
echo "✅ Docker Desktop 已安装"

# 检查 Docker 是否运行
echo ""
echo "[2/5] 检查 Docker 运行状态..."
if ! docker info &> /dev/null; then
    echo "❌ 错误：Docker Desktop 未运行"
    echo ""
    echo "请启动 Docker Desktop："
    echo "1. 在应用程序中找到 Docker"
    echo "2. 双击启动"
    echo "3. 等待顶部菜单栏的 Docker 图标显示正常"
    echo "4. 重新运行此脚本"
    echo ""
    exit 1
fi
echo "✅ Docker Desktop 正在运行"

# 检查是否已存在 n8n 容器
echo ""
echo "[3/5] 检查现有 n8n 容器..."
if docker ps -a | grep -q n8n; then
    echo "⚠️  检测到已存在的 n8n 容器"
    echo ""
    read -p "是否删除现有容器并重新安装？(y/n): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "正在删除现有容器..."
        docker stop n8n 2>/dev/null
        docker rm n8n 2>/dev/null
        echo "✅ 已删除现有容器"
    else
        echo "安装已取消"
        exit 0
    fi
else
    echo "✅ 未检测到现有容器"
fi

# 创建 n8n 数据目录
echo ""
echo "[4/5] 创建数据目录..."
mkdir -p ~/.n8n
echo "✅ 数据目录已创建：~/.n8n"

# 创建 n8n 容器
echo ""
echo "[5/5] 创建 n8n 容器..."
docker run -d \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  --restart unless-stopped \
  n8nio/n8n

if [ $? -eq 0 ]; then
    echo "✅ n8n 容器创建成功"
    echo ""
    echo "=========================================="
    echo "  安装完成！"
    echo "=========================================="
    echo ""
    echo "📝 下一步操作："
    echo "1. 等待 10-20 秒，让 n8n 完全启动"
    echo "2. 打开浏览器，访问：http://localhost:5678"
    echo "3. 创建您的 n8n 账号"
    echo "4. 开始使用 n8n 工作流平台"
    echo ""
    echo "💡 提示："
    echo "- 查看容器状态：docker ps"
    echo "- 查看容器日志：docker logs n8n"
    echo "- 停止容器：docker stop n8n"
    echo "- 启动容器：docker start n8n"
    echo ""
else
    echo "❌ 错误：n8n 容器创建失败"
    echo ""
    echo "请检查："
    echo "1. Docker Desktop 是否正常运行"
    echo "2. 端口 5678 是否被占用"
    echo "3. 网络连接是否正常"
    echo ""
    exit 1
fi
