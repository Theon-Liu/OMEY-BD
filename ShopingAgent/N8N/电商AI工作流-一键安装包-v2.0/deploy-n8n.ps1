# n8n 部署脚本
# 自动创建数据目录、拉取镜像、启动容器

$ErrorActionPreference = "Stop"

function Write-ColorOutput {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

try {
    Write-ColorOutput "正在部署 n8n 工作流平台..." "Yellow"
    Write-Host ""

    # 1. 创建数据目录
    Write-ColorOutput "1. 创建 n8n 数据目录..." "Yellow"
    $n8nDataPath = "C:\n8n_data"

    if (-not (Test-Path $n8nDataPath)) {
        New-Item -ItemType Directory -Path $n8nDataPath -Force | Out-Null
        Write-ColorOutput "   ✓ 数据目录已创建: $n8nDataPath" "Green"
    } else {
        Write-ColorOutput "   ✓ 数据目录已存在: $n8nDataPath" "Green"
    }

    Write-Host ""

    # 2. 检查是否已有 n8n 容器
    Write-ColorOutput "2. 检查现有 n8n 容器..." "Yellow"
    $existingContainer = docker ps -a --filter "name=n8n" --format "{{.Names}}" 2>$null

    if ($existingContainer -eq "n8n") {
        Write-ColorOutput "   发现现有 n8n 容器" "Yellow"

        # 检查容器状态
        $containerStatus = docker inspect -f '{{.State.Running}}' n8n 2>$null

        if ($containerStatus -eq "true") {
            Write-ColorOutput "   ✓ n8n 容器已在运行" "Green"
            Write-Host ""
            Write-ColorOutput "跳过部署，使用现有容器" "Green"
            return
        } else {
            Write-ColorOutput "   容器已停止，正在启动..." "Yellow"
            docker start n8n | Out-Null

            if ($LASTEXITCODE -eq 0) {
                Write-ColorOutput "   ✓ n8n 容器已启动" "Green"
                Write-Host ""
                Write-ColorOutput "使用现有容器，部署完成" "Green"
                return
            } else {
                Write-ColorOutput "   × 启动失败，将删除并重新创建" "Red"
                docker rm -f n8n | Out-Null
            }
        }
    }

    Write-Host ""

    # 3. 拉取 n8n 镜像
    Write-ColorOutput "3. 拉取 n8n Docker 镜像（约 200-300MB）..." "Yellow"
    Write-ColorOutput "   这可能需要几分钟，请耐心等待..." "Gray"
    Write-Host ""

    docker pull n8nio/n8n

    if ($LASTEXITCODE -ne 0) {
        throw "拉取 n8n 镜像失败"
    }

    Write-Host ""
    Write-ColorOutput "   ✓ n8n 镜像拉取完成" "Green"
    Write-Host ""

    # 4. 启动 n8n 容器
    Write-ColorOutput "4. 启动 n8n 容器..." "Yellow"

    $dockerCommand = "docker run -d --name n8n --restart unless-stopped -p 5678:5678 -v C:\n8n_data:/home/node/.n8n n8nio/n8n"

    docker run -d --name n8n --restart unless-stopped -p 5678:5678 -v C:\n8n_data:/home/node/.n8n n8nio/n8n | Out-Null

    if ($LASTEXITCODE -ne 0) {
        throw "启动 n8n 容器失败"
    }

    Write-ColorOutput "   ✓ n8n 容器已启动" "Green"
    Write-Host ""

    # 5. 等待 n8n 服务就绪
    Write-ColorOutput "5. 等待 n8n 服务启动..." "Yellow"

    $maxRetries = 30
    $retryCount = 0
    $n8nReady = $false

    while ($retryCount -lt $maxRetries) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:5678" -TimeoutSec 2 -UseBasicParsing -ErrorAction SilentlyContinue
            if ($response.StatusCode -eq 200) {
                $n8nReady = $true
                break
            }
        } catch {
            # n8n 还未就绪
        }

        $retryCount++
        Write-Host "   等待中... ($retryCount/$maxRetries)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }

    if (-not $n8nReady) {
        Write-ColorOutput "   ⚠ n8n 启动时间较长，但容器已运行" "Yellow"
        Write-ColorOutput "   请稍后手动访问 http://localhost:5678" "Yellow"
    } else {
        Write-ColorOutput "   ✓ n8n 服务已就绪" "Green"
    }

    Write-Host ""

    # 6. 创建桌面快捷方式
    Write-ColorOutput "6. 创建桌面快捷方式..." "Yellow"

    $desktopPath = [Environment]::GetFolderPath("Desktop")
    $shortcutPath = Join-Path $desktopPath "n8n 工作流平台.url"

    $shortcutContent = @"
[InternetShortcut]
URL=http://localhost:5678
IconIndex=0
"@

    Set-Content -Path $shortcutPath -Value $shortcutContent -Encoding ASCII
    Write-ColorOutput "   ✓ 桌面快捷方式已创建" "Green"

    Write-Host ""

    # 7. 自动打开浏览器
    Write-ColorOutput "7. 打开 n8n 界面..." "Yellow"
    Start-Sleep -Seconds 2
    Start-Process "http://localhost:5678"
    Write-ColorOutput "   ✓ 浏览器已打开" "Green"

    Write-Host ""
    Write-ColorOutput "========================================" "Green"
    Write-ColorOutput "  n8n 部署成功！" "Green"
    Write-ColorOutput "========================================" "Green"
    Write-Host ""
    Write-ColorOutput "访问地址：http://localhost:5678" "Cyan"
    Write-ColorOutput "数据目录：C:\n8n_data" "Gray"
    Write-Host ""
    Write-ColorOutput "常用命令：" "Gray"
    Write-ColorOutput "  停止 n8n:   docker stop n8n" "Gray"
    Write-ColorOutput "  启动 n8n:   docker start n8n" "Gray"
    Write-ColorOutput "  重启 n8n:   docker restart n8n" "Gray"
    Write-ColorOutput "  查看日志:   docker logs n8n" "Gray"
    Write-Host ""

} catch {
    Write-ColorOutput "" "Red"
    Write-ColorOutput "========================================" "Red"
    Write-ColorOutput "  n8n 部署失败" "Red"
    Write-ColorOutput "========================================" "Red"
    Write-ColorOutput "" "Red"
    Write-ColorOutput "错误信息：$_" "Red"
    Write-Host ""
    throw
}
