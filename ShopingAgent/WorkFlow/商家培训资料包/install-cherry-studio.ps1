# Cherry Studio 一键安装配置脚本
# 版本: v1.0
# 日期: 2026-01-13
# 说明: 自动下载、安装和配置 Cherry Studio AI 客户端

# 设置错误处理
$ErrorActionPreference = "Stop"

# 配置参数
$CHERRY_STUDIO_VERSION = "latest"
$DOWNLOAD_URL = "https://github.com/kangfenmao/cherry-studio/releases/latest/download/Cherry-Studio-Setup.exe"
$INSTALL_DIR = "$env:LOCALAPPDATA\Programs\Cherry Studio"
$DESKTOP_SHORTCUT = "$env:USERPROFILE\Desktop\Cherry Studio.lnk"
$LOG_DIR = ".\logs"
$LOG_FILE = "$LOG_DIR\cherry-studio-install-$(Get-Date -Format 'yyyyMMdd-HHmmss').log"

# 创建日志目录
if (-not (Test-Path $LOG_DIR)) {
    New-Item -ItemType Directory -Path $LOG_DIR -Force | Out-Null
}

# 日志函数
function Write-Log {
    param([string]$Message, [string]$Level = "INFO")
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $logMessage = "[$timestamp] [$Level] $Message"
    Add-Content -Path $LOG_FILE -Value $logMessage

    switch ($Level) {
        "ERROR" { Write-Host $Message -ForegroundColor Red }
        "SUCCESS" { Write-Host $Message -ForegroundColor Green }
        "WARNING" { Write-Host $Message -ForegroundColor Yellow }
        default { Write-Host $Message }
    }
}

# 显示欢迎信息
function Show-Welcome {
    Clear-Host
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host "   Cherry Studio 一键安装配置工具" -ForegroundColor Cyan
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "本工具将帮助您：" -ForegroundColor White
    Write-Host "  1. 下载 Cherry Studio 最新版本" -ForegroundColor White
    Write-Host "  2. 自动安装到系统" -ForegroundColor White
    Write-Host "  3. 配置 DeerAPI 连接" -ForegroundColor White
    Write-Host "  4. 创建桌面快捷方式" -ForegroundColor White
    Write-Host ""
    Write-Host "预计耗时: 5-10 分钟" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host ""
}

# 检查管理员权限
function Test-AdminPrivilege {
    Write-Log "检查管理员权限..."
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

    if (-not $isAdmin) {
        Write-Log "警告: 未以管理员身份运行，某些功能可能受限" "WARNING"
        return $false
    }

    Write-Log "管理员权限检查通过" "SUCCESS"
    return $true
}

# 检查网络连接
function Test-NetworkConnection {
    Write-Log "检查网络连接..."
    try {
        $response = Test-Connection -ComputerName "github.com" -Count 2 -Quiet
        if ($response) {
            Write-Log "网络连接正常" "SUCCESS"
            return $true
        }
    } catch {
        Write-Log "网络连接失败: $_" "ERROR"
        return $false
    }
    return $false
}

# 下载 Cherry Studio
function Download-CherryStudio {
    Write-Log "开始下载 Cherry Studio..."
    Write-Host ""
    Write-Host "正在从 GitHub 下载最新版本..." -ForegroundColor Yellow
    Write-Host "下载地址: $DOWNLOAD_URL" -ForegroundColor Gray
    Write-Host ""

    $downloadPath = "$env:TEMP\Cherry-Studio-Setup.exe"

    try {
        # 使用 WebClient 下载并显示进度
        $webClient = New-Object System.Net.WebClient
        $webClient.DownloadFile($DOWNLOAD_URL, $downloadPath)

        if (Test-Path $downloadPath) {
            $fileSize = (Get-Item $downloadPath).Length / 1MB
            Write-Log "下载完成! 文件大小: $([math]::Round($fileSize, 2)) MB" "SUCCESS"
            return $downloadPath
        } else {
            Write-Log "下载失败: 文件不存在" "ERROR"
            return $null
        }
    } catch {
        Write-Log "下载失败: $_" "ERROR"
        Write-Host ""
        Write-Host "提示: 如果下载失败，可以手动下载:" -ForegroundColor Yellow
        Write-Host "  1. 访问: https://github.com/kangfenmao/cherry-studio/releases" -ForegroundColor White
        Write-Host "  2. 下载最新版本的 Cherry-Studio-Setup.exe" -ForegroundColor White
        Write-Host "  3. 双击运行安装程序" -ForegroundColor White
        return $null
    }
}

# 安装 Cherry Studio
function Install-CherryStudio {
    param([string]$InstallerPath)

    Write-Log "开始安装 Cherry Studio..."
    Write-Host ""
    Write-Host "正在启动安装程序..." -ForegroundColor Yellow
    Write-Host "请在安装向导中按照提示操作" -ForegroundColor White
    Write-Host ""

    try {
        # 静默安装（如果支持）
        $process = Start-Process -FilePath $InstallerPath -ArgumentList "/S" -Wait -PassThru

        if ($process.ExitCode -eq 0) {
            Write-Log "Cherry Studio 安装成功!" "SUCCESS"
            return $true
        } else {
            Write-Log "安装程序返回错误代码: $($process.ExitCode)" "WARNING"
            # 尝试普通安装
            Start-Process -FilePath $InstallerPath -Wait
            return $true
        }
    } catch {
        Write-Log "安装失败: $_" "ERROR"
        return $false
    }
}

# 配置 DeerAPI
function Configure-DeerAPI {
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host "   配置 DeerAPI 连接" -ForegroundColor Cyan
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host ""

    # 询问用户是否已有 DeerAPI 密钥
    $hasApiKey = Read-Host "您是否已经有 DeerAPI 的 API 密钥? (Y/N)"

    if ($hasApiKey -eq "Y" -or $hasApiKey -eq "y") {
        Write-Host ""
        Write-Host "请输入您的 DeerAPI 密钥:" -ForegroundColor Yellow
        $apiKey = Read-Host "API Key"

        if ($apiKey) {
            # 保存配置到文件
            $configPath = "$env:USERPROFILE\.cherry-studio-config.json"
            $config = @{
                apiProvider = "DeerAPI"
                apiKey = $apiKey
                baseUrl = "https://api.deerapi.com/v1"
            }

            $config | ConvertTo-Json | Set-Content -Path $configPath
            Write-Log "DeerAPI 配置已保存到: $configPath" "SUCCESS"

            Write-Host ""
            Write-Host "配置信息已保存!" -ForegroundColor Green
            Write-Host "首次启动 Cherry Studio 时，请导入此配置文件" -ForegroundColor Yellow
        }
    } else {
        Write-Host ""
        Write-Host "请先完成 DeerAPI 的注册和购买:" -ForegroundColor Yellow
        Write-Host "  1. 访问: https://www.deerapi.com" -ForegroundColor White
        Write-Host "  2. 注册账号并购买 API 节点和算力" -ForegroundColor White
        Write-Host "  3. 获取 API 密钥" -ForegroundColor White
        Write-Host "  4. 在 Cherry Studio 中手动配置" -ForegroundColor White
        Write-Host ""
        Write-Host "详细步骤请参考《DeerAPI购买配置指南.md》" -ForegroundColor Cyan
    }
}

# 创建桌面快捷方式
function Create-DesktopShortcut {
    Write-Log "创建桌面快捷方式..."

    try {
        # 查找 Cherry Studio 可执行文件
        $exePaths = @(
            "$INSTALL_DIR\Cherry Studio.exe",
            "$env:LOCALAPPDATA\Programs\Cherry Studio\Cherry Studio.exe",
            "$env:ProgramFiles\Cherry Studio\Cherry Studio.exe"
        )

        $exePath = $null
        foreach ($path in $exePaths) {
            if (Test-Path $path) {
                $exePath = $path
                break
            }
        }

        if ($exePath) {
            $WshShell = New-Object -ComObject WScript.Shell
            $Shortcut = $WshShell.CreateShortcut($DESKTOP_SHORTCUT)
            $Shortcut.TargetPath = $exePath
            $Shortcut.WorkingDirectory = Split-Path $exePath
            $Shortcut.Description = "Cherry Studio AI 客户端"
            $Shortcut.Save()

            Write-Log "桌面快捷方式创建成功" "SUCCESS"
            return $true
        } else {
            Write-Log "未找到 Cherry Studio 可执行文件" "WARNING"
            return $false
        }
    } catch {
        Write-Log "创建快捷方式失败: $_" "WARNING"
        return $false
    }
}

# 显示完成信息
function Show-CompletionMessage {
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Green
    Write-Host "   安装完成!" -ForegroundColor Green
    Write-Host "============================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Cherry Studio 已成功安装到您的系统" -ForegroundColor White
    Write-Host ""
    Write-Host "下一步操作:" -ForegroundColor Yellow
    Write-Host "  1. 双击桌面上的 Cherry Studio 图标启动程序" -ForegroundColor White
    Write-Host "  2. 在设置中配置 DeerAPI 连接信息" -ForegroundColor White
    Write-Host "  3. 开始使用 AI 助手功能" -ForegroundColor White
    Write-Host ""
    Write-Host "配置帮助:" -ForegroundColor Yellow
    Write-Host "  - 查看《Cherry Studio配置说明.md》了解详细配置步骤" -ForegroundColor White
    Write-Host "  - 查看《DeerAPI购买配置指南.md》了解 API 配置" -ForegroundColor White
    Write-Host ""
    Write-Host "日志文件: $LOG_FILE" -ForegroundColor Gray
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Green
    Write-Host ""
}

# 主函数
function Main {
    Show-Welcome

    # 等待用户确认
    Write-Host "按任意键开始安装..." -ForegroundColor Yellow
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    Write-Host ""

    Write-Log "开始 Cherry Studio 安装流程"

    # 检查管理员权限
    Test-AdminPrivilege

    # 检查网络连接
    if (-not (Test-NetworkConnection)) {
        Write-Host ""
        Write-Host "网络连接失败，无法继续安装" -ForegroundColor Red
        Write-Host "请检查网络连接后重试" -ForegroundColor Yellow
        Write-Host ""
        Read-Host "按回车键退出"
        exit 1
    }

    # 下载 Cherry Studio
    $installerPath = Download-CherryStudio
    if (-not $installerPath) {
        Write-Host ""
        Write-Host "下载失败，安装终止" -ForegroundColor Red
        Write-Host ""
        Read-Host "按回车键退出"
        exit 1
    }

    # 安装 Cherry Studio
    if (-not (Install-CherryStudio -InstallerPath $installerPath)) {
        Write-Host ""
        Write-Host "安装失败，请查看日志文件: $LOG_FILE" -ForegroundColor Red
        Write-Host ""
        Read-Host "按回车键退出"
        exit 1
    }

    # 配置 DeerAPI
    Configure-DeerAPI

    # 创建桌面快捷方式
    Create-DesktopShortcut

    # 清理临时文件
    if (Test-Path $installerPath) {
        Remove-Item $installerPath -Force -ErrorAction SilentlyContinue
        Write-Log "已清理临时文件"
    }

    # 显示完成信息
    Show-CompletionMessage

    Write-Log "Cherry Studio 安装流程完成"

    # 询问是否立即启动
    Write-Host "是否立即启动 Cherry Studio? (Y/N): " -NoNewline -ForegroundColor Yellow
    $launch = Read-Host

    if ($launch -eq "Y" -or $launch -eq "y") {
        $exePaths = @(
            "$INSTALL_DIR\Cherry Studio.exe",
            "$env:LOCALAPPDATA\Programs\Cherry Studio\Cherry Studio.exe",
            "$env:ProgramFiles\Cherry Studio\Cherry Studio.exe"
        )

        foreach ($path in $exePaths) {
            if (Test-Path $path) {
                Start-Process $path
                Write-Log "已启动 Cherry Studio"
                break
            }
        }
    }

    Write-Host ""
    Write-Host "感谢使用! 祝您使用愉快!" -ForegroundColor Cyan
    Write-Host ""
    Read-Host "按回车键退出"
}

# 执行主函数
try {
    Main
} catch {
    Write-Log "发生未预期的错误: $_" "ERROR"
    Write-Host ""
    Write-Host "安装过程中发生错误，请查看日志文件: $LOG_FILE" -ForegroundColor Red
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}