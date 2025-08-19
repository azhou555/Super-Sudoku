# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all
import os

# Get the base directory
base_dir = os.path.dirname(os.path.abspath(SPEC))

datas = [
    (os.path.join(base_dir, 'solving_sudoku.pdf'), '.'),
    (os.path.join(base_dir, 'install_ai_deps.py'), '.'),
    (os.path.join(base_dir, 'install_ai_deps.bat'), '.'),
    (os.path.join(base_dir, 'install_ai_deps.sh'), '.')
]
binaries = []
hiddenimports = []  # AI libraries loaded dynamically when needed

a = Analysis(
    [os.path.join(base_dir, 'app.py')],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib', 'pandas', 'numpy.distutils', 'scipy', 'PIL', 'tkinter',
        'unittest', 'pydoc', 'doctest',
        'argparse', 'multiprocessing', 'concurrent.futures', 'asyncio',
        'test', 'tests', '__pycache__',
        # AI/ML libraries - loaded dynamically when needed
        'langchain', 'langchain_community', 'langchain_openai', 'langchain_core',
        'langchain_text_splitters', 'openai', 'tiktoken', 'pydantic_core',
        'numpy', 'torch', 'tensorflow', 'sklearn', 'transformers'
    ],
    noarchive=False,
    optimize=2,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SuperSudoku',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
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
    name='SuperSudoku'
)

app = BUNDLE(
    coll,
    name='SuperSudoku.app',
    icon=os.path.join(base_dir, 'icon.png'),
    bundle_identifier='com.supersudoku.app',
    version='1.0.0',
    info_plist={
        'CFBundleName': 'Super Sudoku',
        'CFBundleDisplayName': 'Super Sudoku',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'CFBundleExecutable': 'SuperSudoku',
        'CFBundleIdentifier': 'com.supersudoku.app',
        'LSMinimumSystemVersion': '10.13.0',
        'NSHighResolutionCapable': True,
        'NSPrincipalClass': 'NSApplication',
        'NSRequiresAquaSystemAppearance': False,
    },
)