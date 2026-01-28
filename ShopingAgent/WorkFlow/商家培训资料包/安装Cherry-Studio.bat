@echo off
chcp 65001 >nul
title Cherry Studio 一键安装

echo.
echo ============================================
echo    Cherry Studio 一键安装工具
echo ============================================
echo.
echo 正在启动安装程序...
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0install-cherry-studio.ps1"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo 安装过程中出现错误
    echo.
    pause
)
