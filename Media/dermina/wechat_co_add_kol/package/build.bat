@echo off
chcp 65001 >nul
echo ========================================
echo   WeChat BD Bot - Build exe
echo ========================================
echo.

cd /d "%~dp0\.."
set "ROOT=%cd%"
set "EXE_OUT=%ROOT%\exe"

python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    python -m pip install pyinstaller
)

if exist "%ROOT%\build" rmdir /s /q "%ROOT%\build"
if exist "%ROOT%\dist" rmdir /s /q "%ROOT%\dist"

echo Building ...
REM 注意：--hidden-import 只能导入 Python 模块，不能打包整个目录
REM step1_uia 和 step3_uia 必须用 --add-data 显式添加，否则打包后目录不存在导致导入失败
python -m PyInstaller --noconfirm --name wecom_bot --windowed ^
    --paths "%ROOT%" ^
    --paths "%ROOT%\step1" ^
    --paths "%ROOT%\step1_uia" ^
    --paths "%ROOT%\step2" ^
    --paths "%ROOT%\step3" ^
    --paths "%ROOT%\step3_uia" ^
    --add-data "%ROOT%\step1\templates;step1\templates" ^
    --add-data "%ROOT%\step3\templates;step3\templates" ^
    --add-data "%ROOT%\step1_uia;step1_uia" ^
    --add-data "%ROOT%\step3_uia;step3_uia" ^
    --hidden-import yaml --hidden-import requests ^
    --hidden-import certifi ^
    --hidden-import cv2 --hidden-import numpy ^
    --hidden-import pyautogui --hidden-import pyperclip ^
    --hidden-import mss --hidden-import PIL ^
    --hidden-import win32gui --hidden-import win32con ^
    --hidden-import win32api ^
    --hidden-import pywinauto ^
    --hidden-import pywinauto.application ^
    --hidden-import pywinauto.controls.uiawrapper ^
    --hidden-import feishu_client --hidden-import flow ^
    --hidden-import actions --hidden-import window ^
    --hidden-import step1_uia --hidden-import step1_uia.flow ^
    --hidden-import step2 --hidden-import step2.poll_contacts ^
    --hidden-import step3 --hidden-import step3.flow ^
    --hidden-import step3.feishu ^
    --hidden-import step3_uia --hidden-import step3_uia.flow ^
    --hidden-import updater ^
    --hidden-import reporter ^
    --hidden-import winocr ^
    "%ROOT%\main.py"

if errorlevel 1 (
    echo.
    echo [error] Build failed!
    pause
    exit /b 1
)

if exist "%EXE_OUT%" rmdir /s /q "%EXE_OUT%"
mkdir "%EXE_OUT%"
xcopy /e /i /y "dist\wecom_bot" "%EXE_OUT%"
copy "%ROOT%\config.yaml" "%EXE_OUT%\config.yaml" >nul
copy "%ROOT%\version.txt" "%EXE_OUT%\version.txt" >nul

rmdir /s /q "%ROOT%\dist"
rmdir /s /q "%ROOT%\build"
del /q "%ROOT%\wecom_bot.spec" 2>nul

echo.
echo ========================================
echo   Done! Output: exe\wecom_bot.exe
echo ========================================

echo.
echo Packaging zip for release...
del /q "%ROOT%\wecom_bot.zip" 2>nul
powershell -Command "Compress-Archive -Path '%EXE_OUT%\*' -DestinationPath '%ROOT%\wecom_bot.zip'"
if exist "%ROOT%\wecom_bot.zip" (
    echo   wecom_bot.zip created.
) else (
    echo   [warn] zip creation failed.
)
echo.
pause
