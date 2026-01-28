# 打包脚本
# 将一键安装包的所有文件打包成 ZIP 文件

$ErrorActionPreference = "Stop"

# 设置打包参数
$PackageName = "电商AI工作流-一键安装包-v1.0"
$PackageDate = Get-Date -Format "yyyyMMdd"
$ZipFileName = "${PackageName}-${PackageDate}.zip"
$ZipFilePath = Join-Path $PSScriptRoot $ZipFileName

# 需要打包的文件列表
$FilesToPackage = @(
    "一键安装.bat",
    "install.ps1",
    "check-env.ps1",
    "deploy-n8n.ps1",
    "安装说明.md",
    "常见问题排查.md"
)

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  创建一键安装包" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查文件是否存在
Write-Host "检查文件..." -ForegroundColor Yellow
$missingFiles = @()

foreach ($file in $FilesToPackage) {
    $filePath = Join-Path $PSScriptRoot $file
    if (Test-Path $filePath) {
        Write-Host "  [√] $file" -ForegroundColor Green
    } else {
        Write-Host "  [×] $file (文件不存在)" -ForegroundColor Red
        $missingFiles += $file
    }
}

if ($missingFiles.Count -gt 0) {
    Write-Host ""
    Write-Host "错误：以下文件不存在，无法打包" -ForegroundColor Red
    foreach ($file in $missingFiles) {
        Write-Host "  - $file" -ForegroundColor Red
    }
    Write-Host ""
    Read-Host "按回车键退出"
    exit 1
}

Write-Host ""

# 删除旧的 ZIP 文件（如果存在）
if (Test-Path $ZipFilePath) {
    Write-Host "删除旧的安装包..." -ForegroundColor Yellow
    Remove-Item $ZipFilePath -Force
    Write-Host "  [√] 已删除旧文件" -ForegroundColor Green
    Write-Host ""
}

# 创建临时目录
$TempDir = Join-Path $env:TEMP "n8n_installer_temp"
if (Test-Path $TempDir) {
    Remove-Item $TempDir -Recurse -Force
}
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null

Write-Host "复制文件到临时目录..." -ForegroundColor Yellow

# 复制文件到临时目录
foreach ($file in $FilesToPackage) {
    $sourcePath = Join-Path $PSScriptRoot $file
    $destPath = Join-Path $TempDir $file
    Copy-Item $sourcePath $destPath
    Write-Host "  [√] $file" -ForegroundColor Green
}

Write-Host ""

# 创建 ZIP 文件
Write-Host "创建 ZIP 压缩包..." -ForegroundColor Yellow

try {
    # 获取临时目录中的所有文件
    $filesToCompress = Get-ChildItem -Path $TempDir -File

    # 使用 Compress-Archive 创建 ZIP
    Compress-Archive -Path $filesToCompress.FullName -DestinationPath $ZipFilePath -CompressionLevel Optimal

    Write-Host "  [√] ZIP 文件已创建" -ForegroundColor Green
} catch {
    Write-Host "  [×] 创建 ZIP 失败: $_" -ForegroundColor Red
    Remove-Item $TempDir -Recurse -Force
    Read-Host "按回车键退出"
    exit 1
}

# 清理临时目录
Remove-Item $TempDir -Recurse -Force

# 获取 ZIP 文件信息
$zipInfo = Get-Item $ZipFilePath
$zipSizeMB = [math]::Round($zipInfo.Length / 1MB, 2)

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  打包完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "文件名称：$ZipFileName" -ForegroundColor Cyan
Write-Host "文件大小：${zipSizeMB} MB" -ForegroundColor Cyan
Write-Host "文件位置：$ZipFilePath" -ForegroundColor Cyan
Write-Host ""
Write-Host "包含文件：" -ForegroundColor Gray
foreach ($file in $FilesToPackage) {
    Write-Host "  - $file" -ForegroundColor Gray
}
Write-Host ""
Write-Host "现在可以将此 ZIP 文件发送给客户了。" -ForegroundColor Green
Write-Host ""

# 询问是否打开文件所在位置
$response = Read-Host "是否打开文件所在位置？(Y/N)"
if ($response -eq "Y" -or $response -eq "y") {
    explorer.exe /select,$ZipFilePath
}
