#!/bin/bash

# Docker Desktop - Mac 安装脚本
# 版本：v1.0
# 日期：2026-01-16

echo "=========================================="
echo "  Docker Desktop - Mac 安装向导"
echo "=========================================="
echo ""

# 检查是否已安装 Docker Desktop
echo "[1/6] 检查 Docker Desktop 安装状态..."
if command -v docker &> /dev/null; then
    echo "✅ 检测到 Docker Desktop 已安装"
    echo ""
    DOCKER_VERSION=$(docker --version)
    echo "当前版本：$DOCKER_VERSION"
    echo ""
    read -p "是否重新安装？(y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "安装已取消"
        echo ""
        echo "提示：如果 Docker Desktop 未运行，请手动启动："
        echo "1. 在应用程序中找到 Docker"
        echo "2. 双击启动"
        echo "3. 等待顶部菜单栏的 Docker 图标显示正常"
        exit 0
    fi
else
    echo "⚠️  未检测到 Docker Desktop"
    echo "将开始安装流程..."
fi

echo ""
echo "=========================================="
echo "  安装方式选择"
echo "=========================================="
echo ""
echo "请选择安装方式："
echo "1. 使用 Homebrew 安装（推荐，自动化程度高）"
echo "2. 手动下载安装（适合不想安装 Homebrew 的用户）"
echo ""
read -p "请输入选项 (1 或 2): " -n 1 -r
echo ""

if [[ $REPLY == "1" ]]; then
    # 使用 Homebrew 安装
    echo ""
    echo "=========================================="
    echo "  方式一：使用 Homebrew 安装"
    echo "=========================================="
    echo ""

    # 检查 Homebrew 是否安装
    echo "[2/6] 检查 Homebrew..."
    if ! command -v brew &> /dev/null; then
        echo "⚠️  未检测到 Homebrew"
        echo ""
        echo "Homebrew 是 Mac 上最流行的包管理器，可以方便地安装各种软件。"
        echo ""
        read -p "是否安装 Homebrew？(y/n): " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            echo ""
            echo "正在安装 Homebrew..."
            echo "注意：安装过程中可能需要输入您的 Mac 密码"
            echo ""
            /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

            if [ $? -eq 0 ]; then
                echo "✅ Homebrew 安装成功"
            else
                echo "❌ Homebrew 安装失败"
                echo ""
                echo "您可以："
                echo "1. 重新运行此脚本"
                echo "2. 选择手动安装方式"
                echo "3. 访问 https://brew.sh 查看详细安装说明"
                exit 1
            fi
        else
            echo "已取消安装"
            echo "请选择手动安装方式或稍后重新运行此脚本"
            exit 0
        fi
    else
        echo "✅ Homebrew 已安装"
    fi

    # 使用 Homebrew 安装 Docker Desktop
    echo ""
    echo "[3/6] 使用 Homebrew 安装 Docker Desktop..."
    echo "注意：下载大小约 500MB-1GB，请耐心等待"
    echo ""

    brew install --cask docker

    if [ $? -eq 0 ]; then
        echo "✅ Docker Desktop 安装成功"
    else
        echo "❌ Docker Desktop 安装失败"
        echo ""
        echo "可能的原因："
        echo "1. 网络连接问题"
        echo "2. 磁盘空间不足"
        echo "3. 权限问题"
        echo ""
        echo "建议："
        echo "1. 检查网络连接"
        echo "2. 确保有足够的磁盘空间（至少 5GB）"
        echo "3. 重新运行此脚本"
        exit 1
    fi

elif [[ $REPLY == "2" ]]; then
    # 手动下载安装
    echo ""
    echo "=========================================="
    echo "  方式二：手动下载安装"
    echo "=========================================="
    echo ""

    # 检测芯片类型
    ARCH=$(uname -m)
    if [[ "$ARCH" == "arm64" ]]; then
        echo "检测到 Apple Silicon (M1/M2/M3) 芯片"
        DOWNLOAD_URL="https://desktop.docker.com/mac/main/arm64/Docker.dmg"
    else
        echo "检测到 Intel 芯片"
        DOWNLOAD_URL="https://desktop.docker.com/mac/main/amd64/Docker.dmg"
    fi

    echo ""
    echo "请按照以下步骤操作："
    echo ""
    echo "1. 打开浏览器，访问："
    echo "   https://www.docker.com/products/docker-desktop"
    echo ""
    echo "2. 点击 'Download for Mac' 按钮"
    echo ""
    echo "3. 根据您的芯片类型下载："
    echo "   - Apple Silicon (M1/M2/M3)：选择 'Mac with Apple chip'"
    echo "   - Intel 芯片：选择 'Mac with Intel chip'"
    echo ""
    echo "4. 下载完成后，双击 Docker.dmg 文件"
    echo ""
    echo "5. 将 Docker 图标拖到 Applications 文件夹"
    echo ""
    read -p "完成上述步骤后按回车键继续..."

    # 检查是否安装成功
    if [ -d "/Applications/Docker.app" ]; then
        echo "✅ 检测到 Docker Desktop 已安装"
    else
        echo "❌ 未检测到 Docker Desktop"
        echo "请确保已将 Docker 拖到 Applications 文件夹"
        exit 1
    fi
else
    echo "无效的选项"
    exit 1
fi

# 启动 Docker Desktop
echo ""
echo "[4/6] 启动 Docker Desktop..."
echo ""
echo "请按照以下步骤操作："
echo ""
echo "1. 在 Applications 文件夹中找到 Docker"
echo "   或按 Command + 空格，搜索 'Docker'"
echo ""
echo "2. 双击启动 Docker Desktop"
echo ""
echo "3. 首次启动时："
echo "   - 可能需要输入 Mac 密码授权"
echo "   - 需要同意服务条款（点击 'Accept'）"
echo "   - 可以选择是否发送使用统计（可选）"
echo ""
echo "4. 等待 Docker Desktop 完全启动"
echo "   - 顶部菜单栏会出现 Docker 图标（鲸鱼）"
echo "   - 图标不再闪烁，显示为正常状态"
echo ""
read -p "完成上述步骤后按回车键继续..."

# 验证 Docker 是否运行
echo ""
echo "[5/6] 验证 Docker Desktop 运行状态..."
echo ""

# 等待 Docker 启动（最多等待 60 秒）
COUNTER=0
MAX_WAIT=60

while [ $COUNTER -lt $MAX_WAIT ]; do
    if docker info &> /dev/null; then
        echo "✅ Docker Desktop 正在运行"
        break
    fi

    if [ $COUNTER -eq 0 ]; then
        echo "等待 Docker Desktop 启动..."
    fi

    sleep 2
    COUNTER=$((COUNTER + 2))

    if [ $COUNTER -ge $MAX_WAIT ]; then
        echo "❌ Docker Desktop 启动超时"
        echo ""
        echo "请检查："
        echo "1. Docker Desktop 是否已启动"
        echo "2. 是否已同意服务条款"
        echo "3. 顶部菜单栏的 Docker 图标是否正常"
        echo ""
        echo "如果问题持续，请："
        echo "1. 重启 Docker Desktop"
        echo "2. 重启 Mac"
        echo "3. 重新安装 Docker Desktop"
        exit 1
    fi
done

# 显示 Docker 版本信息
echo ""
echo "[6/6] 检查 Docker 版本..."
DOCKER_VERSION=$(docker --version)
echo "✅ $DOCKER_VERSION"

echo ""
echo "=========================================="
echo "  安装完成！"
echo "=========================================="
echo ""
echo "📝 Docker Desktop 已成功安装并运行"
echo ""
echo "💡 常用命令："
echo "- 查看 Docker 版本：docker --version"
echo "- 查看 Docker 信息：docker info"
echo "- 查看运行的容器：docker ps"
echo "- 查看所有容器：docker ps -a"
echo ""
echo "📖 下一步："
echo "1. 运行 n8n 安装脚本：./n8n-install-mac.sh"
echo "2. 或查看 README.md 了解完整的安装流程"
echo ""
echo "🎉 祝您使用愉快！"
echo ""
