"""PyInstaller 打包入口 — scraper 模块

避免 scraper 包的相对导入问题，直接调用 main()。
用法：pyinstaller scraper.spec
"""
from scraper_wxstore.main import main

if __name__ == "__main__":
    main()
