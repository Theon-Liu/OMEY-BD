# 一键开启 SSH 服务脚本（需要管理员权限运行）
# 右键此文件 -> 使用 PowerShell 运行（或以管理员身份运行）

Write-Host "=== 正在安装 OpenSSH Server ===" -ForegroundColor Cyan

# 检查是否已安装
$sshCapability = Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH.Server*'

if ($sshCapability.State -ne 'Installed') {
    Write-Host "正在安装 OpenSSH Server，请稍等..." -ForegroundColor Yellow
    Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0
    Write-Host "安装完成！" -ForegroundColor Green
} else {
    Write-Host "OpenSSH Server 已安装" -ForegroundColor Green
}

# 启动服务并设为自动启动
Write-Host "正在启动 SSH 服务..." -ForegroundColor Cyan
Start-Service sshd
Set-Service -Name sshd -StartupType Automatic

# 添加防火墙规则
$rule = Get-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -ErrorAction SilentlyContinue
if (-not $rule) {
    New-NetFirewallRule -Name 'OpenSSH-Server-In-TCP' -DisplayName 'OpenSSH Server (sshd)' `
        -Enabled True -Direction Inbound -Protocol TCP -Action Allow -LocalPort 22
    Write-Host "防火墙规则已添加" -ForegroundColor Green
}

# 显示结果
Write-Host ""
Write-Host "=== SSH 服务已就绪 ===" -ForegroundColor Green
Write-Host "用户名: $env:USERNAME" -ForegroundColor Yellow
Write-Host "请把这个用户名告诉你的朋友！" -ForegroundColor Yellow
Write-Host ""
pause
