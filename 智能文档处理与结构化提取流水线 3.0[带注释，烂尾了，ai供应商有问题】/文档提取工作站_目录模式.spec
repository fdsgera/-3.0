# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 配置文件 - 目录模式
用于打包"企业级智能文档提取工作站 v3.0"
输出：包含所有依赖的文件夹（启动速度快，便于调试）
"""

block_cipher = None

a = Analysis(
    ['gui_main.py'],  # 主入口文件
    pathex=[],
    binaries=[],
    datas=[
        # 应用程序图标
        ('app_icon.ico', '.'),
    ],
    hiddenimports=[
        # ============ 本地模块（关键！）============
        # 必须显式声明，否则 PyInstaller 无法找到
        'src',
        'src.interfaces',
        'src.exceptions',
        'src.pipeline',
        'src.implementations',
        'src.implementations.readers',
        'src.implementations.extractors',
        'src.implementations.notifiers',
        'src.gui',
        'src.gui.main_window',
        'src.gui.config_manager',
        'src.gui.extraction_thread',
        'src.gui.path_utils',
        
        # ============ 核心依赖 ============
        'anthropic',
        'anthropic.types',
        'anthropic.resources',
        'anthropic._client',
        'anthropic._base_client',
        
        # ============ HTTP 客户端 ============
        'aiohttp',
        'aiohttp.client',
        'aiohttp.connector',
        'aiohttp.helpers',
        
        # ============ 数据验证 ============
        'pydantic',
        'pydantic.fields',
        'pydantic.main',
        'pydantic.types',
        'pydantic_core',
        
        # ============ 重试机制 ============
        'tenacity',
        
        # ============ 文档处理 ============
        'PyPDF2',
        'PyPDF2._reader',
        'PyPDF2._writer',
        'docx',
        'docx.document',
        'docx.oxml',
        'docx.text',
        
        # ============ PyQt6 ============
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'PyQt6.sip',
        
        # ============ asyncio ============
        'asyncio',
        'asyncio.events',
        'asyncio.base_events',
        'asyncio.runners',
        'asyncio.tasks',
        
        # ============ 标准库（可能被遗漏）============
        'json',
        'pathlib',
        'typing',
        'dataclasses',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除不需要的大型库，减小文件大小
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'PIL',
        'tkinter',
        'test',
        'unittest',
        'pytest',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# ============ 目录模式配置 ============
# 使用 COLLECT 而不是 EXE 的单文件模式
exe = EXE(
    pyz,
    a.scripts,
    [],  # 不包含 a.binaries, a.zipfiles, a.datas（这些会在 COLLECT 中处理）
    exclude_binaries=True,  # 关键：不将二进制文件打包到 exe 中
    name='文档提取工作站',
    debug=False,  # 设置为 True 可以看到详细的调试信息
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # 使用 UPX 压缩（需要安装 UPX）
    console=False,  # False = 无控制台窗口（GUI 模式）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app_icon.ico',  # 应用程序图标
)

# ============ 收集所有文件到目录 ============
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='文档提取工作站',  # 输出文件夹名称
)
