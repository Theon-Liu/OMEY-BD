#!/bin/bash

# Cherry Studio - Mac 安装脚本
# 版本：v1.0
# 日期：2026-01-16

echo "=========================================="
echo "  Cherry Studio - Mac 安装向导"
echo "=========================================="
echo ""

# 检查系统版本
echo "[1/4] 检查系统版本..."
OS_VERSION=$(sw_vers -productVersion)
echo "✅ 当前系统版本：macOS $OS_VERSION"

# 下载 Cherry Studio
echo ""
echo "[2/4] 准备下载 Cherry Studio..."
echo ""
echo "请选择下载方式："
echo "1. 自动下载（推荐）"
echo "2. 手动下载"
echo ""
read -p "请输入选项 (1 或 2): " -n 1 -r
echo ""

if [[ $REPLY == "1" ]]; then
    # 自动下载
    echo ""
    echo "正在下载 Cherry Studio..."
    echo "下载地址：https://github.com/kangfenmao/cherry-studio/releases/latest"
    echo ""

    # 检测芯片类型
    ARCH=$(uname -m)
    if [[ "$ARCH" == "arm64" ]]; then
        echo "检测到 Apple Silicon (M1/M2/M3) 芯片"
        DOWNLOAD_URL="https://github.com/kangfenmao/cherry-studio/releases/latest/download/CherryStudio-mac-arm64.dmg"
    else
        echo "检测到 Intel 芯片"
        DOWNLOAD_URL="https://github.com/kangfenmao/cherry-studio/releases/latest/download/CherryStudio-mac-x64.dmg"
    fi

    echo "正在下载到：~/Downloads/CherryStudio.dmg"
    echo ""

    if command -v curl &> /dev/null; then
        curl -L -o ~/Downloads/CherryStudio.dmg "$DOWNLOAD_URL"
    elif command -v wget &> /dev/null; then
        wget -O ~/Downloads/CherryStudio.dmg "$DOWNLOAD_URL"
    else
        echo "❌ 错误：未找到 curl 或 wget 下载工具"
        echo "请选择手动下载方式"
        exit 1
    fi

    if [ $? -eq 0 ]; then
        echo "✅ 下载完成"
        DMG_PATH="~/Downloads/CherryStudio.dmg"
    else
        echo "❌ 下载失败"
        echo "请尝试手动下载"
        exit 1
    fi

elif [[ $REPLY == "2" ]]; then
    # 手动下载
    echo ""
    echo "请按照以下步骤手动下载："
    echo ""
    echo "1. 打开浏览器，访问："
    echo "   https://github.com/kangfenmao/cherry-studio/releases/latest"
    echo ""
    echo "2. 根据您的 Mac 芯片类型下载对应版本："
    echo "   - Apple Silicon (M1/M2/M3)：下载 arm64 版本"
    echo "   - Intel 芯片：下载 x64 版本"
    echo ""
    echo "3. 下载完成后，将文件保存到"下载"文件夹"
    echo ""
    read -p "下载完成后按回车键继续..."

    DMG_PATH="~/Downloads/CherryStudio.dmg"
    if [ ! -f "$DMG_PATH" ]; then
        echo "❌ 错误：未找到下载的文件"
        echo "请确保文件名为：CherryStudio.dmg"
        echo "并且位于：~/Downloads/ 目录"
        exit 1
    fi
else
    echo "无效的选项"
    exit 1
fi

# 安装 Cherry Studio
echo ""
echo "[3/4] 安装 Cherry Studio..."
echo ""
echo "正在挂载安装镜像..."

# 展开路径
DMG_PATH=$(eval echo $DMG_PATH)

# 挂载 DMG
hdiutil attach "$DMG_PATH" -nobrowse -quiet

if [ $? -ne 0 ]; then
    echo "❌ 错误：无法挂载安装镜像"
    exit 1
fi

echo "正在复制应用程序..."

# 查找挂载点
VOLUME_PATH=$(ls -d /Volumes/Cherry* 2>/dev/null | head -n 1)

if [ -z "$VOLUME_PATH" ]; then
    echo "❌ 错误：未找到挂载的卷"
    exit 1
fi

# 复制应用到应用程序文件夹
cp -R "$VOLUME_PATH/Cherry Studio.app" /Applications/

if [ $? -eq 0 ]; then
    echo "✅ 应用程序已复制到"应用程序"文件夹"
else
    echo "❌ 错误：复制失败"
    hdiutil detach "$VOLUME_PATH" -quiet
    exit 1
fi

# 卸载 DMG
echo "正在清理..."
hdiutil detach "$VOLUME_PATH" -quiet

echo "✅ 安装完成"

# 配置说明
echo ""
echo "[4/4] 配置说明"
echo ""
echo "=========================================="
echo "  安装成功！"
echo "=========================================="
echo ""
echo "📝 下一步操作："
echo ""
echo "1. 打开 Cherry Studio："
echo "   - 在"应用程序"文件夹中找到 Cherry Studio"
echo "   - 或按 Command + 空格，搜索"Cherry Studio""
echo ""
echo "2. 首次打开可能会提示安全警告："
echo "   - 打开"系统偏好设置" → "安全性与隐私""
echo "   - 点击"仍要打开"按钮"
echo ""
echo "3. 配置 DeerAPI："
echo "   - 打开 Cherry Studio 设置"
echo "   - 添加 DeerAPI 提供商"
echo "   - 填入您的 API 密钥"
echo ""
echo "💡 详细配置步骤请参考："
echo "   《CherryStudio配置说明-Mac版.md》"
echo ""
echo "🎉 祝您使用愉快！"
echo ""
