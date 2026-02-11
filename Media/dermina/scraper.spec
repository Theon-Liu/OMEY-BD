# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec — 微信小店达人采集工具

打包策略：
  - onedir 模式（非 onefile），因为 Playwright driver 含 node.exe (~99MB)，
    onefile 每次启动都要解压，太慢
  - 收集完整 playwright driver（node.exe + JS 运行时）
  - 排除不需要的大包（tkinter/numpy/scipy 等）
  - 输出到 scraper_wxstore/exe/ 目录
"""
import os
from PyInstaller.utils.hooks import collect_all

# Playwright 需要完整的 driver 目录（node.exe + package/）
pw_datas, pw_binaries, pw_hiddenimports = collect_all('playwright')

a = Analysis(
    ['build_scraper.py'],
    pathex=[],
    binaries=pw_binaries,
    datas=pw_datas,
    hiddenimports=[
        'scraper_wxstore',
        'scraper_wxstore.config',
        'scraper_wxstore.cookie_manager',
        'scraper_wxstore.navigator',
        'scraper_wxstore.extractor',
        'scraper_wxstore.feishu_writer',
        'scraper_wxstore.main',
        'yaml',
        'requests',
        'asyncio',
    ] + pw_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter', 'matplotlib', 'numpy', 'scipy', 'pandas',
        'PIL', 'cv2', 'torch', 'transformers', 'sklearn',
        'notebook', 'IPython', 'jupyter',
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='scraper_wxstore',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,       # 保留命令行窗口，显示采集进度
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='scraper_wxstore',
)
