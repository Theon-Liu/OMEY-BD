@echo off
chcp 65001 >nul
echo ========================================
echo   微信小店达人采集工具 - 打包脚本
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] 清理旧构建...
if exist build rd /s /q build
if exist dist rd /s /q dist

echo [2/4] 执行 PyInstaller 打包...
pyinstaller scraper.spec --noconfirm
if errorlevel 1 (
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo [3/4] 复制配置文件和目录...
copy /y "scraper_wxstore\config.yaml" "dist\scraper_wxstore\config.yaml"
if not exist "dist\scraper_wxstore\data" mkdir "dist\scraper_wxstore\data"

echo [4/4] 移动到 scraper_wxstore\exe\ ...
if exist "scraper_wxstore\exe" rd /s /q "scraper_wxstore\exe"
mkdir "scraper_wxstore\exe"
xcopy /e /i /y "dist\scraper_wxstore" "scraper_wxstore\exe"

echo.
echo ========================================
echo   打包完成！
echo   输出目录: scraper_wxstore\exe\
echo   运行方式: scraper_wxstore\exe\scraper_wxstore.exe
echo ========================================
echo.
echo 使用说明:
echo   1. 编辑 scraper_wxstore\exe\config.yaml 填写飞书凭证
echo   2. 确保电脑已安装 Chrome 浏览器
echo   3. 双击 scraper_wxstore.exe 运行
echo.
pause
