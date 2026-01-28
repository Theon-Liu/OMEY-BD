# 环境检测脚本
# 检测系统是否满足 Docker 和 n8n 的运行要求

param(
    [switch]$Silent
)

$ErrorActionPreference = "SilentlyContinue"

# 创建检测结果对象
$CheckResult = @{
    WindowsVersion = $false
    WindowsEdition = $false
    Memory = $false
    DiskSpace = $false
    Virtualization = $false
    Docker = $false
    Network = $false
    AllPassed = $false
    Warnings = @()
    Errors = @()
}

function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    if (-not $Silent) {
        Write-Host $Message -ForegroundColor $Color
    }
}

function Write-CheckResult {
    param(
        [string]$Item,
        [bool]$Passed,
        [string]$Details = ""
    )

    if ($Passed) {
        Write-ColorOutput "  [√] $Item" "Green"
    } else {
        Write-ColorOutput "  [×] $Item" "Red"
    }

    if ($Details) {
        Write-ColorOutput "      $Details" "Gray"
    }
}

if (-not $Silent) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  系统环境检测" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
}

# 1. 检测 Windows 版本
Write-ColorOutput "正在检测 Windows 版本..." "Yellow"
$osInfo = Get-WmiObject -Class Win32_OperatingSystem
$osVersion = [System.Environment]::OSVersion.Version

if ($osVersion.Major -ge 10) {
    $CheckResult.WindowsVersion = $true
    Write-CheckResult "Windows 版本" $true "$($osInfo.Caption) (版本 $($osVersion.Major).$($osVersion.Minor))"
} else {
    $CheckResult.WindowsVersion = $false
    $CheckResult.Errors += "Windows 版本过低，需要 Windows 10 或更高版本"
    Write-CheckResult "Windows 版本" $false "当前版本过低，需要 Windows 10 或更高版本"
}

# 2. 检测 Windows 版本类型
Write-ColorOutput "`n正在检测 Windows 版本类型..." "Yellow"
$edition = $osInfo.Caption

if ($edition -match "Pro|Professional|Enterprise|Education") {
    $CheckResult.WindowsEdition = $true
    Write-CheckResult "Windows 版本类型" $true "$edition (支持 Docker Desktop)"
} else {
    $CheckResult.WindowsEdition = $false
    Write-CheckResult "Windows 版本类型" $false "$edition (将使用 WSL 2 方案)"

    # 添加详细说明
    if (-not $Silent) {
        Write-Host ""
        Write-Host "      说明：" -ForegroundColor Yellow
        Write-Host "      检测到 Windows 家庭版，将自动使用 WSL 2 方案" -ForegroundColor Gray
        Write-Host "      此方案可行但可能不如专业版稳定" -ForegroundColor Gray
        Write-Host ""
        Write-Host "      建议：升级到专业版（成本约 ¥100-300）获得最佳体验" -ForegroundColor Gray
    }

    # 检查是否支持 WSL 2（需要版本 2004 或更高）
    if ($osVersion.Build -lt 19041) {
        $CheckResult.Errors += "Windows 版本过低（内部版本 $($osVersion.Build)），WSL 2 需要版本 2004（19041）或更高"
        Write-Host ""
        Write-Host "      错误：Windows 版本过低" -ForegroundColor Red
        Write-Host "      当前内部版本：$($osVersion.Build)" -ForegroundColor Red
        Write-Host "      需要版本：19041 或更高" -ForegroundColor Red
    }
}

# 3. 检测内存
Write-ColorOutput "`n正在检测系统内存..." "Yellow"
$totalMemoryGB = [math]::Round($osInfo.TotalVisibleMemorySize / 1MB, 2)

if ($totalMemoryGB -ge 4) {
    $CheckResult.Memory = $true
    Write-CheckResult "系统内存" $true "${totalMemoryGB}GB (满足要求)"

    if ($totalMemoryGB -lt 8) {
        $CheckResult.Warnings += "内存为 ${totalMemoryGB}GB，建议 8GB 以上以获得更好性能"
    }
} else {
    $CheckResult.Memory = $false
    $CheckResult.Errors += "内存不足 4GB，无法运行 Docker Desktop"
    Write-CheckResult "系统内存" $false "${totalMemoryGB}GB (不足 4GB)"
}

# 4. 检测磁盘空间
Write-ColorOutput "`n正在检测磁盘空间..." "Yellow"
$drive = Get-WmiObject Win32_LogicalDisk -Filter "DeviceID='C:'"
$freeSpaceGB = [math]::Round($drive.FreeSpace / 1GB, 2)

if ($freeSpaceGB -ge 10) {
    $CheckResult.DiskSpace = $true
    Write-CheckResult "C盘可用空间" $true "${freeSpaceGB}GB (满足要求)"
} else {
    $CheckResult.DiskSpace = $false
    $CheckResult.Errors += "C盘可用空间不足 10GB"
    Write-CheckResult "C盘可用空间" $false "${freeSpaceGB}GB (不足 10GB)"
}

# 5. 检测虚拟化
Write-ColorOutput "`n正在检测虚拟化支持..." "Yellow"
$virtualization = $false

# 方法1：通过 systeminfo 检测
$systemInfo = systeminfo
if ($systemInfo -match "Hyper-V Requirements.*Virtualization Enabled In Firmware: Yes") {
    $virtualization = $true
}

# 方法2：通过 WMI 检测（备用）
if (-not $virtualization) {
    $cpu = Get-WmiObject Win32_Processor
    if ($cpu.VirtualizationFirmwareEnabled) {
        $virtualization = $true
    }
}

$CheckResult.Virtualization = $virtualization

if ($virtualization) {
    Write-CheckResult "虚拟化支持" $true "已在 BIOS 中启用"
} else {
    $CheckResult.Errors += "虚拟化未启用，需要在 BIOS 中开启 Virtualization Technology"
    Write-CheckResult "虚拟化支持" $false "未启用（需要在 BIOS 中开启）"
}

# 6. 检测 Docker 安装状态
Write-ColorOutput "`n正在检测 Docker Desktop..." "Yellow"
$dockerInstalled = $false

# 检查 Docker 命令是否可用
$dockerVersion = docker --version 2>$null
if ($LASTEXITCODE -eq 0) {
    $dockerInstalled = $true
}

# 检查 Docker Desktop 进程
if (-not $dockerInstalled) {
    $dockerProcess = Get-Process "Docker Desktop" -ErrorAction SilentlyContinue
    if ($dockerProcess) {
        $dockerInstalled = $true
    }
}

$CheckResult.Docker = $dockerInstalled

if ($dockerInstalled) {
    Write-CheckResult "Docker Desktop" $true "已安装 ($dockerVersion)"
} else {
    Write-CheckResult "Docker Desktop" $false "未安装（将自动下载安装）"
}

# 7. 检测网络连接
Write-ColorOutput "`n正在检测网络连接..." "Yellow"
$networkOK = $false

try {
    $response = Test-Connection -ComputerName "www.docker.com" -Count 1 -Quiet
    if ($response) {
        $networkOK = $true
    }
} catch {
    $networkOK = $false
}

$CheckResult.Network = $networkOK

if ($networkOK) {
    Write-CheckResult "网络连接" $true "可以访问互联网"
} else {
    $CheckResult.Warnings += "网络连接异常，可能影响下载速度"
    Write-CheckResult "网络连接" $false "无法访问 docker.com（请检查网络）"
}

# 汇总结果
# 家庭版不再视为致命错误，只要其他条件满足即可
$CheckResult.AllPassed = $CheckResult.WindowsVersion -and
                         $CheckResult.Memory -and
                         $CheckResult.DiskSpace -and
                         $CheckResult.Virtualization

# 输出汇总
if (-not $Silent) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "  检测结果汇总" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""

    if ($CheckResult.AllPassed) {
        if ($CheckResult.WindowsEdition) {
            Write-Host "  ✓ 系统满足所有安装要求" -ForegroundColor Green
        } else {
            Write-Host "  ✓ 系统满足基本要求（将使用 WSL 2 方案）" -ForegroundColor Yellow
        }
    } else {
        Write-Host "  × 系统不满足安装要求" -ForegroundColor Red
    }

    if ($CheckResult.Errors.Count -gt 0) {
        Write-Host ""
        Write-Host "  错误项：" -ForegroundColor Red
        foreach ($error in $CheckResult.Errors) {
            Write-Host "    - $error" -ForegroundColor Red
        }
    }

    if ($CheckResult.Warnings.Count -gt 0) {
        Write-Host ""
        Write-Host "  警告项：" -ForegroundColor Yellow
        foreach ($warning in $CheckResult.Warnings) {
            Write-Host "    - $warning" -ForegroundColor Yellow
        }
    }

    Write-Host ""
}

return $CheckResult

