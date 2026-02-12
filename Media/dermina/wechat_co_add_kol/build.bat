@echo off
chcp 65001 >nul
echo 正在打包企业微信机器人...

pyinstaller --noconfirm --onefile --windowed ^
    --name "企业微信机器人" ^
    --add-data "config.example.yaml;." ^
    --hidden-import "yaml" ^
    --hidden-import "PIL" ^
    main.py

echo.
echo 打包完成！exe 文件在 dist 目录下
pause
