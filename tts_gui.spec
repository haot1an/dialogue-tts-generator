# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Dialogue TTS Generator.

Build command (run from tts_gui/ directory):
    pyinstaller tts_gui.spec --clean --noconfirm
"""

import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect customtkinter themes and assets
ctk_datas = collect_data_files('customtkinter')

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[
        # Bundle ffmpeg.exe for Windows
        ('vendor/ffmpeg/ffmpeg.exe', 'vendor/ffmpeg'),
    ],
    datas=[
        ('assets/', 'assets'),
        *ctk_datas,
    ],
    hiddenimports=[
        'edge_tts',
        'aiohttp',
        'aiofiles',
        'pygame',
        'pygame.mixer',
        'pydub',
        'pydub.audio_segment',
        'appdirs',
        'app',
        'app.core',
        'app.models',
        'app.panels',
        'app.utils',
        'app.widgets',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy', 'PIL', 'scipy', 'pandas'],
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
    exclude_binaries=True,    # --onedir mode
    name='DialogueTTSGenerator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,            # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if sys.platform == 'win32' else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='DialogueTTSGenerator',
)
