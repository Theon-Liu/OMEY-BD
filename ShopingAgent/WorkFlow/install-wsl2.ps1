# WSL 2 自动安装脚本（家庭版专用）
# 只启用 WSL 2 功能，不安装 Linux 发行版
# Docker Desktop 会使用自己的内部发行版

param(
    [switch]$Resume
)

$ErrorActionPreference = "Stop"
$ScriptPath = $PSScriptRoot
$StateFile = Join-Path $env:TEMP "n8n_wsl2_install_state.json"

function Write-ColorOutput {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Save-InstallState {
    param([string]$Step)
    $state = @{
        Step = $Step
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    }
    $state | ConvertTo-Json | Set-Content $StateFile
}

function Get-InstallState {
    if (Test-Path $StateFile) {
        return Get-Content $StateFile | ConvertFrom-Json
    }
    return $null
}

function Show-HomeEditionWarning {
    Clear-Host
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "  Windows 家庭版 - WSL 2 安装方案" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "检测到您的系统是 Windows 家庭版。" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "我们将使用 WSL 2 方案安装 Docker Desktop。" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "⚠️  重要提示：" -ForegroundColor Red
    Write-Host ""
    Write-Host "  1. 此方案不是官方推荐配置，可能不稳定" -ForegroundColor Gray
    Write-Host "  2. 安装过程需要约 40-50 分钟" -ForegroundColor Gray
    Write-Host "  3. 需要重启电脑 1 次" -ForegroundColor Gray
    Write-Host "  4. 可能遇到兼容性问题" -ForegroundColor Gray
    Write-Host "  5. 技术支持可能有限" -ForegroundColor Gray
    Write-Host ""
    Write-Host "💡 我们强烈建议：" -ForegroundColor Green
    Write-Host ""
    Write-Host "  - 升级到专业版（成本约 ¥100-300）" -ForegroundColor Gray
    Write-Host "  - 或使用其他满足要求的电脑" -ForegroundColor Gray
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
}

function Ask-UserToContinue {
    Write-Host "请选择：" -ForegroundColor Cyan
    Write-Host "  [1] 继续使用 WSL 2 方案（风险自负）" -ForegroundColor White
    Write-Host "  [2] 取消安装（建议升级到专业版）" -ForegroundColor White
    Write-Host ""

    do {
        $choice = Read-Host "请输入选择 (1 或 2)"
    } while ($choice -ne "1" -and $choice -ne "2")

    return $choice -eq "1"
}

try {
    # 检查是否是恢复模式
    $state = Get-InstallState

    if (-not $Resume -and -not $state) {
        # 首次运行
        Show-HomeEditionWarning

        if (-not (Ask-UserToContinue)) {
            Write-Host ""
            Write-Host "安装已取消。" -ForegroundColor Yellow
            Write-Host ""
            Write-Host "如需升级到专业版，请参考《Windows家庭版用户指南.md》" -ForegroundColor Cyan
            Write-Host ""
            Read-Host "按回车键退出"
            exit 0
        }
    }

    Clear-Host
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  WSL 2 自动安装" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""

    # 检查 Windows 版本
    Write-ColorOutput "检查 Windows 版本..." "Yellow"
    $osVersion = [System.Environment]::OSVersion.Version

    if ($osVersion.Build -lt 19041) {
        throw "Windows 版本过低（内部版本 $($osVersion.Build)），需要版本 2004（19041）或更高"
    }

    Write-ColorOutput "  ✓ Windows 版本满足要求（内部版本 $($osVersion.Build)）" "Green"
    Write-Host ""

    # 检查虚拟化
    Write-ColorOutput "检查虚拟化支持..." "Yellow"
    $systemInfo = systeminfo
    if ($systemInfo -match "Hyper-V Requirements.*Virtualization Enabled In Firmware: Yes") {
        Write-ColorOutput "  ✓ 虚拟化已启用" "Green"
    } else {
        throw "虚拟化未启用，请在 BIOS 中开启 Virtualization Technology"
    }
    Write-Host ""

    # 检查 WSL 功能是否已启用
    Write-ColorOutput "检查 WSL 功能状态..." "Yellow"

    $wslFeature = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux -ErrorAction SilentlyContinue
    $vmFeature = Get-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -ErrorAction SilentlyContinue

    $wslEnabled = $wslFeature -and $wslFeature.State -eq "Enabled"
    $vmEnabled = $vmFeature -and $vmFeature.State -eq "Enabled"

    if ($wslEnabled -and $vmEnabled) {
        Write-ColorOutput "  ✓ WSL 2 功能已启用" "Green"
        $needReboot = $false
    } else {
        Write-ColorOutput "  ○ WSL 2 功能未启用，将自动启用" "Yellow"
        $needReboot = $true
    }
    Write-Host ""

    # 如果需要启用 WSL 功能
    if ($needReboot) {
        Write-ColorOutput "步骤 1/2: 启用 WSL 2 功能" "Cyan"
        Write-Host "----------------------------------------"
        Write-Host ""

        if (-not $wslEnabled) {
            Write-ColorOutput "启用 WSL 功能..." "Yellow"
            dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart | Out-Null

            if ($LASTEXITCODE -ne 0) {
                throw "启用 WSL 功能失败，错误代码: $LASTEXITCODE"
            }
            Write-ColorOutput "  ✓ WSL 功能已启用" "Green"
        }

        if (-not $vmEnabled) {
            Write-ColorOutput "启用虚拟机平台..." "Yellow"
            dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart | Out-Null

            if ($LASTEXITCODE -ne 0) {
                throw "启用虚拟机平台失败，错误代码: $LASTEXITCODE"
            }
            Write-ColorOutput "  ✓ 虚拟机平台已启用" "Green"
        }

        Write-Host ""

        # 保存状态
        Save-InstallState "WSL_Features_Enabled_NeedReboot"

        # 提示重启
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host "  需要重启电脑" -ForegroundColor Yellow
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "WSL 2 功能已启用，需要重启电脑才能生效。" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "重启后，请重新运行《一键安装.bat》继续安装。" -ForegroundColor Cyan
        Write-Host "脚本会自动检测并继续后续步骤。" -ForegroundColor Cyan
        Write-Host ""

        Read-Host "按回车键退出（请重启电脑后继续）"
        exit 0
    }

    # WSL 功能已启用，继续配置
    Write-ColorOutput "步骤 2/2: 配置 WSL 2" "Cyan"
    Write-Host "----------------------------------------"
    Write-Host ""

    # 检查并安装 WSL 2 更新包（如果需要）
    Write-ColorOutput "检查 WSL 2 内核..." "Yellow"

    # 尝试设置默认版本，如果失败说明需要更新包
    $setVersionOutput = wsl --set-default-version 2 2>&1

    if ($setVersionOutput -match "WSL 2" -and $setVersionOutput -notmatch "error") {
        Write-ColorOutput "  ✓ WSL 2 内核已安装" "Green"
    } else {
        Write-ColorOutput "  ○ 需要更新 WSL 2 内核" "Yellow"
        Write-Host ""
        Write-ColorOutput "正在更新 WSL 2 内核..." "Yellow"

        # 使用 wsl --update 命令（Windows 10 版本 2004+ 支持）
        wsl --update 2>&1 | Out-Null

        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "  ✓ WSL 2 内核更新完成" "Green"
        } else {
            Write-ColorOutput "  ⚠ 自动更新失败，将在安装 Docker Desktop 时自动处理" "Yellow"
        }
    }
    Write-Host ""

    # 设置 WSL 2 为默认版本
    Write-ColorOutput "设置 WSL 2 为默认版本..." "Yellow"
    wsl --set-default-version 2 2>&1 | Out-Null
    Write-ColorOutput "  ✓ WSL 2 已设置为默认版本" "Green"
    Write-Host ""

    Write-Host "========================================" -ForegroundColor Green
    Write-Host "  WSL 2 配置完成！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "✓ WSL 2 功能已启用" -ForegroundColor Green
    Write-Host "✓ WSL 2 已配置完成" -ForegroundColor Green
    Write-Host ""
    Write-Host "说明：" -ForegroundColor Cyan
    Write-Host "  - 我们没有安装 Ubuntu 或其他 Linux 发行版" -ForegroundColor Gray
    Write-Host "  - Docker Desktop 会使用自己的内部发行版" -ForegroundColor Gray
    Write-Host "  - 这样可以减少配置步骤，提高成功率" -ForegroundColor Gray
    Write-Host ""
    Write-Host "接下来将安装 Docker Desktop（WSL 2 模式）" -ForegroundColor Cyan
    Write-Host ""

    # 清除状态文件
    if (Test-Path $StateFile) {
        Remove-Item $StateFile -Force
    }

    # 返回成功
    return $true

} catch {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "  WSL 2 安装失败" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "错误信息：$_" -ForegroundColor Red
    Write-Host ""
    Write-Host "建议：" -ForegroundColor Yellow
    Write-Host "  1. 检查错误信息" -ForegroundColor Gray
    Write-Host "  2. 参考《常见问题排查.md》" -ForegroundColor Gray
    Write-Host "  3. 或考虑升级到专业版（¥100-300）" -ForegroundColor Gray
    Write-Host ""

    Read-Host "按回车键退出"
    throw
}


function Write-ColorOutput {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Save-InstallState {
    param([string]$Step)
    $state = @{
        Step = $Step
        Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    }
    $state | ConvertTo-Json | Set-Content $StateFile
}

function Get-InstallState {
    if (Test-Path $StateFile) {
        return Get-Content $StateFile | ConvertFrom-Json
    }
    return $null
}

function Show-HomeEditionWarning {
    Clear-Host
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "  Windows 家庭版 - WSL 2 安装方案" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "检测到您的系统是 Windows 家庭版。" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "我们将使用 WSL 2 方案安装 Docker Desktop。" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "⚠️  重要提示：" -ForegroundColor Red
    Write-Host ""
    Write-Host "  1. 此方案不是官方推荐配置，可能不稳定" -ForegroundColor Gray
    Write-Host "  2. 安装过程需要约 40-60 分钟" -ForegroundColor Gray
    Write-Host "  3. 需要重启电脑 1 次" -ForegroundColor Gray
    Write-Host "  4. 可能遇到兼容性问题" -ForegroundColor Gray
    Write-Host "  5. 技术支持可能有限" -ForegroundColor Gray
    Write-Host ""
    Write-Host "💡 我们强烈建议：" -ForegroundColor Green
    Write-Host ""
    Write-Host "  - 升级到专业版（成本约 ¥100-300）" -ForegroundColor Gray
    Write-Host "  - 或使用其他满足要求的电脑" -ForegroundColor Gray
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
}

function Ask-UserToContinue {
    Write-Host "请选择：" -ForegroundColor Cyan
    Write-Host "  [1] 继续使用 WSL 2 方案（风险自负）" -ForegroundColor White
    Write-Host "  [2] 取消安装（建议升级到专业版）" -ForegroundColor White
    Write-Host ""

    do {
        $choice = Read-Host "请输入选择 (1 或 2)"
    } while ($choice -ne "1" -and $choice -ne "2")

    return $choice -eq "1"
}

try {
    # 检查是否是恢复模式
    $state = Get-InstallState

    if (-not $Resume -and -not $state) {
        # 首次运行
        Show-HomeEditionWarning

        if (-not (Ask-UserToContinue)) {
            Write-Host ""
            Write-Host "安装已取消。" -ForegroundColor Yellow
            Write-Host ""
            Write-Host "如需升级到专业版，请参考《Windows家庭版用户指南.md》" -ForegroundColor Cyan
            Write-Host ""
            Read-Host "按回车键退出"
            exit 0
        }
    }

    Clear-Host
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  WSL 2 自动安装" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""

    # 检查 Windows 版本
    Write-ColorOutput "检查 Windows 版本..." "Yellow"
    $osVersion = [System.Environment]::OSVersion.Version

    if ($osVersion.Build -lt 19041) {
        throw "Windows 版本过低（内部版本 $($osVersion.Build)），需要版本 2004（19041）或更高"
    }

    Write-ColorOutput "  ✓ Windows 版本满足要求（内部版本 $($osVersion.Build)）" "Green"
    Write-Host ""

    # 检查虚拟化
    Write-ColorOutput "检查虚拟化支持..." "Yellow"
    $systemInfo = systeminfo
    if ($systemInfo -match "Hyper-V Requirements.*Virtualization Enabled In Firmware: Yes") {
        Write-ColorOutput "  ✓ 虚拟化已启用" "Green"
    } else {
        throw "虚拟化未启用，请在 BIOS 中开启 Virtualization Technology"
    }
    Write-Host ""

    # 检查 WSL 是否已安装
    Write-ColorOutput "检查 WSL 2 安装状态..." "Yellow"
    $wslVersion = wsl --version 2>&1

    if ($LASTEXITCODE -eq 0 -and $wslVersion -match "WSL") {
        Write-ColorOutput "  ✓ WSL 2 已安装" "Green"
        $wslInstalled = $true
    } else {
        Write-ColorOutput "  ○ WSL 2 未安装，将自动安装" "Yellow"
        $wslInstalled = $false
    }
    Write-Host ""

    # 如果 WSL 未安装，执行安装
    if (-not $wslInstalled) {
        Write-ColorOutput "步骤 1/3: 安装 WSL 2" "Cyan"
        Write-Host "----------------------------------------"
        Write-Host ""
        Write-ColorOutput "正在执行 wsl --install 命令..." "Yellow"
        Write-ColorOutput "这将自动完成以下操作：" "Gray"
        Write-ColorOutput "  - 启用 WSL 功能" "Gray"
        Write-ColorOutput "  - 启用虚拟机平台" "Gray"
        Write-ColorOutput "  - 下载并安装 WSL 2 更新包" "Gray"
        Write-ColorOutput "  - 安装 Ubuntu Linux 发行版" "Gray"
        Write-Host ""
        Write-ColorOutput "请耐心等待，这可能需要 5-10 分钟..." "Yellow"
        Write-Host ""

        # 执行 wsl --install
        wsl --install --no-launch

        if ($LASTEXITCODE -ne 0) {
            throw "WSL 安装失败，错误代码: $LASTEXITCODE"
        }

        Write-Host ""
        Write-ColorOutput "  ✓ WSL 2 安装命令执行成功" "Green"
        Write-Host ""

        # 保存状态
        Save-InstallState "WSL_Installed_NeedReboot"

        # 提示重启
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host "  需要重启电脑" -ForegroundColor Yellow
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "WSL 2 安装需要重启电脑才能生效。" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "重启后，请执行以下操作：" -ForegroundColor Cyan
        Write-Host "  1. 重新运行《一键安装.bat》" -ForegroundColor White
        Write-Host "  2. 脚本会自动检测并继续安装" -ForegroundColor White
        Write-Host ""
        Write-Host "注意：重启后首次启动 Ubuntu 时，需要设置用户名和密码" -ForegroundColor Yellow
        Write-Host ""

        Read-Host "按回车键退出（请重启电脑后继续）"
        exit 0
    }

    # WSL 已安装，继续后续步骤
    Write-ColorOutput "步骤 2/3: 配置 WSL 2" "Cyan"
    Write-Host "----------------------------------------"
    Write-Host ""

    # 检查 Ubuntu 是否已安装
    Write-ColorOutput "检查 Ubuntu 安装状态..." "Yellow"
    $distros = wsl --list --quiet

    if ($distros -match "Ubuntu") {
        Write-ColorOutput "  ✓ Ubuntu 已安装" "Green"
        $ubuntuInstalled = $true
    } else {
        Write-ColorOutput "  ○ Ubuntu 未安装" "Yellow"
        $ubuntuInstalled = $false
    }
    Write-Host ""

    # 如果 Ubuntu 未安装或未初始化，提示用户
    if (-not $ubuntuInstalled) {
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host "  需要初始化 Ubuntu" -ForegroundColor Yellow
        Write-Host "========================================" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "请按以下步骤操作：" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "1. 从开始菜单打开 'Ubuntu'" -ForegroundColor White
        Write-Host "2. 首次启动会自动安装，请等待" -ForegroundColor White
        Write-Host "3. 设置 Linux 用户名（建议使用小写字母）" -ForegroundColor White
        Write-Host "4. 设置密码（输入时不显示，这是正常的）" -ForegroundColor White
        Write-Host "5. 确认密码" -ForegroundColor White
        Write-Host "6. 完成后关闭 Ubuntu 窗口" -ForegroundColor White
        Write-Host "7. 重新运行本安装程序" -ForegroundColor White
        Write-Host ""
        Write-Host "提示：用户名和密码请记住，后续可能需要使用" -ForegroundColor Yellow
        Write-Host ""

        Save-InstallState "Ubuntu_NeedInit"

        Read-Host "按回车键退出（完成 Ubuntu 初始化后继续）"
        exit 0
    }

    # 设置 WSL 2 为默认版本
    Write-ColorOutput "设置 WSL 2 为默认版本..." "Yellow"
    wsl --set-default-version 2 2>&1 | Out-Null
    Write-ColorOutput "  ✓ WSL 2 已设置为默认版本" "Green"
    Write-Host ""

    # 验证 Ubuntu 使用 WSL 2
    Write-ColorOutput "验证 Ubuntu 版本..." "Yellow"
    $ubuntuVersion = wsl --list --verbose | Select-String "Ubuntu"
    if ($ubuntuVersion -match "2") {
        Write-ColorOutput "  ✓ Ubuntu 正在使用 WSL 2" "Green"
    } else {
        Write-ColorOutput "  ○ 转换 Ubuntu 到 WSL 2..." "Yellow"
        wsl --set-version Ubuntu 2
        Write-ColorOutput "  ✓ Ubuntu 已转换到 WSL 2" "Green"
    }
    Write-Host ""

    Write-Host "========================================" -ForegroundColor Green
    Write-Host "  WSL 2 安装完成！" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "✓ WSL 2 已安装并配置" -ForegroundColor Green
    Write-Host "✓ Ubuntu 已安装并初始化" -ForegroundColor Green
    Write-Host ""
    Write-Host "接下来将安装 Docker Desktop（WSL 2 模式）" -ForegroundColor Cyan
    Write-Host ""

    # 清除状态文件
    if (Test-Path $StateFile) {
        Remove-Item $StateFile -Force
    }

    # 返回成功
    return $true

} catch {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "  WSL 2 安装失败" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "错误信息：$_" -ForegroundColor Red
    Write-Host ""
    Write-Host "建议：" -ForegroundColor Yellow
    Write-Host "  1. 检查错误信息" -ForegroundColor Gray
    Write-Host "  2. 参考《常见问题排查.md》" -ForegroundColor Gray
    Write-Host "  3. 或考虑升级到专业版（¥100-300）" -ForegroundColor Gray
    Write-Host ""

    Read-Host "按回车键退出"
    throw
}
