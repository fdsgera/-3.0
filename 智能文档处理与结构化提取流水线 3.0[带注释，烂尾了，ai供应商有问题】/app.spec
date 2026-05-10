# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

# 这里的重点是：我们要告诉工具，代码现在都在 src 文件夹里
a = Analysis(
    ['gui_main.py'],      # 你的主入口
    pathex=['.'],         # 当前根目录
    binaries=[],
    datas=[],
    hiddenimports=[
        'src',
        'src.gui',
        'src.gui.main_window',
        'src.gui.config_manager',
        'src.gui.extraction_thread',
        'src.gui.path_utils',
        'src.implementations',
        'src.implementations.readers',
        'src.implementations.extractors',
        'src.implementations.notifiers',
        'src.pipeline',
        'src.interfaces',
        'src.exceptions',
        'anthropic',
        'PyQt6',
        'pydantic',
        'tenacity'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='AI智能文档提取工作站_2.0', # 打包出来的文件名
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False, # 设为 False，运行软件时就不会弹出黑框
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)