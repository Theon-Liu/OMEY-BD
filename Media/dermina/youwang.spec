# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for youwang 采集工具"""

from PyInstaller.utils.hooks import collect_all, collect_submodules

# Playwright 完整收集（含 driver/node.exe）
pw_datas, pw_binaries, pw_hiddenimports = collect_all("playwright")

block_cipher = None

a = Analysis(
    ["build_entry.py"],
    pathex=[],
    binaries=pw_binaries,
    datas=pw_datas,
    hiddenimports=[
        "youwang",
        "youwang.main",
        "youwang.config",
        "youwang.cookie_manager",
        "youwang.navigator",
        "youwang.extractor",
        "youwang.feishu_writer",
        "yaml",
        "asyncio",
        "requests",
    ] + pw_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "matplotlib",
        "numpy",
        "scipy",
        "pandas",
        "PIL",
        "cv2",
        "torch",
        "tensorflow",
        "notebook",
        "IPython",
        "pytest",
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="youwang",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="youwang",
)
