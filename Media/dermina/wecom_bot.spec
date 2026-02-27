# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:\\CladueProject\\Media\\dermina\\wechat_co_add_kol\\main.py'],
    pathex=['D:\\CladueProject\\Media\\dermina\\wechat_co_add_kol', 'D:\\CladueProject\\Media\\dermina\\wechat_co_add_kol\\step1', 'D:\\CladueProject\\Media\\dermina\\wechat_co_add_kol\\step2', 'D:\\CladueProject\\Media\\dermina\\wechat_co_add_kol\\step3'],
    binaries=[],
    datas=[('D:\\CladueProject\\Media\\dermina\\wechat_co_add_kol\\step1\\templates', 'step1\\templates'), ('D:\\CladueProject\\Media\\dermina\\wechat_co_add_kol\\step3\\templates', 'step3\\templates')],
    hiddenimports=['yaml', 'requests', 'certifi', 'cv2', 'numpy', 'pyautogui', 'pyperclip', 'mss', 'PIL', 'win32gui', 'win32con', 'feishu_client', 'flow', 'actions', 'window', 'step2', 'step2.poll_contacts', 'step3', 'step3.flow', 'step3.feishu', 'updater', 'reporter', 'winocr'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='wecom_bot',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='wecom_bot',
)
