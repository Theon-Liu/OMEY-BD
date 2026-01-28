@echo off
chcp 65001 >nul
title 电商AI工作流 - 一键安装程序

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo.
    echo ========================================
    echo   需要管理员权限才能继续安装
    echo ========================================
    echo.
    echo 正在请求管理员权限...
    echo.

    :: 以管理员身份重新运行
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

cls
echo.
echo ========================================
echo   电商AI工作流环境 - 一键安装程序
echo ========================================
echo.
echo 本程序将帮助您自动安装：
echo   1. Docker Desktop
echo   2. n8n 工作流平台
echo.
echo 预计耗时：20-40 分钟
echo.
echo ========================================
echo.
pause

:: 检查 PowerShell 版本
powershell -Command "$PSVersionTable.PSVersion.Major" >nul 2>&1
if %errorLevel% neq 0 (
    echo [错误] 未检测到 PowerShell，无法继续安装
    pause
    exit /b 1
)

:: 设置执行策略并运行主安装脚本
echo.
echo [信息] 正在启动安装程序...
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0install.ps1"

if %errorLevel% equ 0 (
    echo.
    echo ========================================
    echo   安装完成！
    echo ========================================
    echo.
) else (
    echo.
    echo ========================================
    echo   安装过程中出现错误
    echo ========================================
    echo.
    echo 请查看日志文件：%~dp0logs\install.log
    echo.
)

pause
