@echo off
REM 初始化项目脚本
powershell -ExecutionPolicy Bypass -File "%~dp0github\system\scripts\init-project.ps1" -Interactive
pause
