# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:/GithubPages/AddonManager/wow_addon_updater/main.py'],
    pathex=[],
    binaries=[],
    datas=[('requirements.txt', '.'), ('wow_theme.py', '.')],
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='WoWAddonUpdater',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['D:/GithubPages/AddonManager/wow_addon_updater/icon.ico'],
)
