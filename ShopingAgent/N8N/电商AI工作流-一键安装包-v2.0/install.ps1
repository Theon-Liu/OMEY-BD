# 主安装脚本
# 自动安装 Docker Desktop 和 n8n

param(
    [string]$LogPath = "$PSScriptRoot\logs"
)

$ErrorActionPreference = "Stop"
$ScriptPath = $PSScriptRoot

# 创建日志目录
if (-not (Test-Path $LogPath)) {
    New-Item -ItemType Directory -Path $LogPath -Force | Out-Null
}

$LogFile = Join-Path $LogPath "install_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"

function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    Add-Content -Path $LogFile -Value $logMessage

    switch ($Level) {
        "ERROR" { Write-Host $Message -ForegroundColor Red }
        "WARNING" { Write-Host $Message -ForegroundColor Yellow }
        "SUCCESS" { Write-Host $Message -ForegroundColor Green }
        default { Write-Host $Message }
    }
}

function Show-Header {
    Clear-Host
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  电商AI工作流环境 - 自动安装程序" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
}

function Wait-UserConfirm {
    param([string]$Message = "按任意键继续...")
    Write-Host ""
    Write-Host $Message -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

try {
    Show-Header
    Write-Log "开始安装程序"

    # 步骤 1: 环境检测
    Write-Host "步骤 1/4: 环境检测" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Log "执行环境检测"

    $checkScript = Join-Path $ScriptPath "check-env.ps1"
    if (-not (Test-Path $checkScript)) {
        throw "找不到环境检测脚本: $checkScript"
    }

    $checkResult = & $checkScript
    Write-Log "环境检测完成"

    # 检查是否是家庭版
    $isHomeEdition = $checkResult.WindowsEdition -eq $false

    # 如果是家庭版，使用 WSL 2 方案
    if ($isHomeEdition) {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host "  检测到 Windows 家庭版" -ForegroundColor Yellow
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "将使用 WSL 2 方案安装 Docker Desktop" -ForegroundColor Cyan
        Write-Host ""
        Write-Log "检测到家庭版，使用 WSL 2 方案"

        # 调用 WSL 2 安装脚本
        $wsl2Script = Join-Path $ScriptPath "install-wsl2.ps1"
        if (-not (Test-Path $wsl2Script)) {
            throw "找不到 WSL 2 安装脚本: $wsl2Script"
        }

        $wsl2Result = & $wsl2Script
        if (-not $wsl2Result) {
            throw "WSL 2 安装失败"
        }

        Write-Log "WSL 2 安装完成"
        Wait-UserConfirm
    }

    # 如果环境检测未通过（非家庭版问题），显示错误并退出
    if (-not $checkResult.AllPassed -and -not $isHomeEdition) {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Red
        Write-Host "  环境检测未通过" -ForegroundColor Red
        Write-Host "========================================" -ForegroundColor Red
        Write-Host ""

        if (-not $checkResult.Virtualization) {
            Write-Host "重要提示：" -ForegroundColor Yellow
            Write-Host "  虚拟化未启用，这是最常见的问题。" -ForegroundColor Yellow
            Write-Host "  请参考《安装说明.md》中的 BIOS 虚拟化开启教程。" -ForegroundColor Yellow
            Write-Host ""
            Write-Host "  常见品牌电脑进入 BIOS 的方法：" -ForegroundColor Gray
            Write-Host "    - 联想/ThinkPad: 开机时按 F1 或 F2" -ForegroundColor Gray
            Write-Host "    - 戴尔: 开机时按 F2" -ForegroundColor Gray
            Write-Host "    - 惠普: 开机时按 F10 或 ESC" -ForegroundColor Gray
            Write-Host "    - 华硕: 开机时按 F2 或 Delete" -ForegroundColor Gray
            Write-Host ""
        }

        Write-Log "环境检测未通过，安装终止" "ERROR"
        Wait-UserConfirm "按任意键退出..."
        exit 1
    }

    Write-Host ""
    Write-Host "✓ 环境检测通过，可以继续安装" -ForegroundColor Green
    Wait-UserConfirm

    # 步骤 2: 安装 Docker Desktop
    Show-Header
    Write-Host "步骤 2/4: 安装 Docker Desktop" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Host ""

    if ($checkResult.Docker) {
        Write-Host "✓ Docker Desktop 已安装，跳过此步骤" -ForegroundColor Green
        Write-Log "Docker Desktop 已安装"
    } else {
        Write-Host "正在准备安装 Docker Desktop..." -ForegroundColor Yellow
        Write-Log "开始安装 Docker Desktop"

        $dockerInstallerUrl = "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"
        $dockerInstallerPath = Join-Path $env:TEMP "DockerDesktopInstaller.exe"

        Write-Host ""
        Write-Host "1. 下载 Docker Desktop 安装包（约 500MB）..." -ForegroundColor Yellow
        Write-Log "下载 Docker Desktop: $dockerInstallerUrl"

        try {
            # 使用 BITS 下载（支持断点续传）
            Import-Module BitsTransfer
            Start-BitsTransfer -Source $dockerInstallerUrl -Destination $dockerInstallerPath -Description "下载 Docker Desktop"
            Write-Host "   ✓ 下载完成" -ForegroundColor Green
            Write-Log "Docker Desktop 下载完成"
        } catch {
            Write-Log "Docker Desktop 下载失败: $_" "ERROR"
            throw "下载 Docker Desktop 失败，请检查网络连接"
        }

        Write-Host ""
        Write-Host "2. 启动 Docker Desktop 安装程序..." -ForegroundColor Yellow
        Write-Host ""
        Write-Host "   重要提示：" -ForegroundColor Yellow
        Write-Host "   - 安装过程中请勾选 'Use WSL 2 instead of Hyper-V'" -ForegroundColor Yellow
        Write-Host "   - 安装完成后需要重启电脑" -ForegroundColor Yellow
        Write-Host "   - 重启后请重新运行本安装程序继续" -ForegroundColor Yellow
        Write-Host ""

        Wait-UserConfirm "按任意键启动 Docker Desktop 安装程序..."

        Write-Log "启动 Docker Desktop 安装程序"
        Start-Process -FilePath $dockerInstallerPath -Wait

        Write-Host ""
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host "  需要重启电脑" -ForegroundColor Yellow
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Docker Desktop 安装完成后，需要重启电脑。" -ForegroundColor Yellow
        Write-Host "重启后，请重新运行《一键安装.bat》继续安装 n8n。" -ForegroundColor Yellow
        Write-Host ""

        Write-Log "Docker Desktop 安装完成，等待用户重启"
        Wait-UserConfirm "按任意键退出（请重启电脑后继续）..."
        exit 0
    }

    # 步骤 3: 等待 Docker 启动
    Show-Header
    Write-Host "步骤 3/4: 等待 Docker 启动" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Host ""

    Write-Host "正在检查 Docker 服务状态..." -ForegroundColor Yellow
    Write-Log "检查 Docker 服务状态"

    $maxRetries = 30
    $retryCount = 0
    $dockerRunning = $false

    while ($retryCount -lt $maxRetries) {
        try {
            $dockerInfo = docker info 2>&1
            if ($LASTEXITCODE -eq 0) {
                $dockerRunning = $true
                break
            }
        } catch {
            # Docker 未启动
        }

        $retryCount++
        Write-Host "  等待 Docker 启动... ($retryCount/$maxRetries)" -ForegroundColor Gray
        Start-Sleep -Seconds 2
    }

    if (-not $dockerRunning) {
        Write-Host ""
        Write-Host "× Docker 未启动" -ForegroundColor Red
        Write-Host ""
        Write-Host "请手动启动 Docker Desktop：" -ForegroundColor Yellow
        Write-Host "  1. 从开始菜单或桌面启动 Docker Desktop" -ForegroundColor Yellow
        Write-Host "  2. 等待任务栏图标变为绿色" -ForegroundColor Yellow
        Write-Host "  3. 重新运行本安装程序" -ForegroundColor Yellow
        Write-Host ""

        Write-Log "Docker 未启动，安装终止" "ERROR"
        Wait-UserConfirm "按任意键退出..."
        exit 1
    }

    Write-Host ""
    Write-Host "✓ Docker 已启动" -ForegroundColor Green
    Write-Log "Docker 服务已启动"
    Wait-UserConfirm

    # 步骤 4: 部署 n8n
    Show-Header
    Write-Host "步骤 4/4: 部署 n8n 工作流平台" -ForegroundColor Cyan
    Write-Host "----------------------------------------"
    Write-Host ""

    Write-Log "开始部署 n8n"

    $deployScript = Join-Path $ScriptPath "deploy-n8n.ps1"
    if (-not (Test-Path $deployScript)) {
        throw "找不到 n8n 部署脚本: $deployScript"
    }

    & $deployScript

    Write-Log "n8n 部署完成"

    # 安装完成
    Show-Header
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "  安装完成！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "✓ Docker Desktop 已安装并运行" -ForegroundColor Green
    Write-Host "✓ n8n 工作流平台已部署" -ForegroundColor Green
    Write-Host ""
    Write-Host "访问地址：http://localhost:5678" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "桌面快捷方式已创建，双击即可打开 n8n。" -ForegroundColor Gray
    Write-Host ""

    Write-Log "安装程序完成" "SUCCESS"

} catch {
    Write-Log "安装过程中发生错误: $_" "ERROR"
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "  安装失败" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "错误信息：$_" -ForegroundColor Red
    Write-Host ""
    Write-Host "日志文件：$LogFile" -ForegroundColor Gray
    Write-Host ""
    Wait-UserConfirm "按任意键退出..."
    exit 1
}

Wait-UserConfirm "按任意键退出..."

