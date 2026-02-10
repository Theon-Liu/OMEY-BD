@echo off
chcp 65001 >nul
echo ========================================
echo  友望数据采集工具 - 打包脚本
echo ========================================
echo.

:: 检查 pyinstaller
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [1/4] 安装 PyInstaller ...
    pip install pyinstaller
) else (
    echo [1/4] PyInstaller 已安装
)

:: 清理旧构建
echo [2/4] 清理旧构建 ...
if exist build rmdir /s /q build
if exist dist\youwang rmdir /s /q dist\youwang

:: 执行打包
echo [3/4] 开始打包（耗时较长，请耐心等待）...
pyinstaller youwang.spec --noconfirm
if errorlevel 1 (
    echo.
    echo [ERROR] 打包失败，请检查上方错误信息
    pause
    exit /b 1
)

:: 复制配置文件 + 创建 data 目录
echo [4/4] 复制配置文件 ...
copy /y youwang\config.example.yaml dist\youwang\config.yaml >nul
if not exist dist\youwang\data mkdir dist\youwang\data

echo.
echo ========================================
echo  打包完成！输出目录: dist\youwang\
echo.
echo  使用方法:
echo    1. 编辑 dist\youwang\config.yaml 填写账号和飞书凭证
echo    2. 双击 dist\youwang\youwang.exe 运行
echo    3. 或命令行: dist\youwang\youwang.exe --pages=1
echo ========================================
pause
