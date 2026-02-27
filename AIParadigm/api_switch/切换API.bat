@echo off
chcp 65001 >nul
cd /d "%~dp0"
python switch_api.py
if %errorlevel% neq 0 (
    echo.
    echo 脚本执行出错，错误码: %errorlevel%
    pause
)
