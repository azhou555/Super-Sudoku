# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [
    ('C:\\Users\\alec1\\Coding Projects\\Super Sudoku\\solving_sudoku.pdf', '.'),
    ('C:\\Users\\alec1\\Coding Projects\\Super Sudoku\\install_ai_deps.py', '.'),
    ('C:\\Users\\alec1\\Coding Projects\\Super Sudoku\\install_ai_deps.bat', '.'),
    ('C:\\Users\\alec1\\Coding Projects\\Super Sudoku\\install_ai_deps.sh', '.')
]
binaries = []
hiddenimports = []  # AI libraries loaded dynamically when needed
# Only collect specific modules instead of everything
# tmp_ret = collect_all('langchain')
# datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
# tmp_ret = collect_all('langchain_community')
# datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
# tmp_ret = collect_all('langchain_openai')
# datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['C:\\Users\\alec1\\Coding Projects\\Super Sudoku\\app.py'],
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
    a.binaries,
    a.datas,
    [],
    name='SuperSudoku',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=['vcruntime140.dll', 'python3*.dll'],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='C:\\Users\\alec1\\Coding Projects\\Super Sudoku\\version_info.txt',
    icon='C:\\Users\\alec1\\Coding Projects\\Super Sudoku\\icon.png',
)
