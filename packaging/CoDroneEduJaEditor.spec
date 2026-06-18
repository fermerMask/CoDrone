# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

PROJECT_ROOT = Path.cwd()

hiddenimports = []
for package_name in [
    "uvicorn",
    "fastapi",
    "starlette",
    "pydantic",
    "codrone_edu",
    "serial",
    "bleak",
]:
    try:
        hiddenimports += collect_submodules(package_name)
    except Exception:
        pass

datas = [
    (str(PROJECT_ROOT / "frontend" / "dist"), "frontend/dist"),
    (str(PROJECT_ROOT / "assets"), "assets"),
]

# codrone_edu may ship small data files depending on version.
try:
    datas += collect_data_files("codrone_edu")
except Exception:
    pass


a = Analysis(
    [str(PROJECT_ROOT / "backend" / "launcher.py")],
    pathex=[str(PROJECT_ROOT / "backend")],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="CoDroneEduJaEditor",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    icon=str(PROJECT_ROOT / "assets" / "codrone_edu_ja.ico"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="CoDroneEduJaEditor",
)
