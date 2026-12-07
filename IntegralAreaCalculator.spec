# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build configuration for Integral Area Calculator.

Build:   pyinstaller --clean --noconfirm IntegralAreaCalculator.spec
Output:  dist/IntegralAreaCalculator.exe   (one standalone file, no console)

Equivalent to:
  pyinstaller --onefile --windowed --name IntegralAreaCalculator main.py
plus: the application icon, explicit hidden imports and excluded unused
packages (smaller and faster EXE).
"""
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

ROOT = Path(SPECPATH)
ICON = ROOT / "resources" / "icons" / "app.ico"

hiddenimports = (
    collect_submodules("app")
    + collect_submodules("mathematics")
    + collect_submodules("visualization")
    + collect_submodules("resources")
    + [
        "matplotlib.backends.backend_qtagg",
        "matplotlib.backends.backend_agg",
        "PySide6.QtPrintSupport",
        "sympy.printing.latex",
        "sympy.utilities.lambdify",
        "mpmath",
    ]
)

excludes = [
    "tkinter", "_tkinter", "matplotlib.backends.backend_tkagg", "matplotlib.backends._backend_tk",
    "PyQt5", "PyQt6", "PySide2", "IPython", "jupyter", "notebook", "pytest", "scipy", "pandas",
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtQuick", "PySide6.QtQml",
    "PySide6.Qt3DCore", "PySide6.QtMultimedia", "PySide6.QtBluetooth", "PySide6.QtCharts",
    "PySide6.QtDataVisualization", "PySide6.QtSql", "PySide6.QtTest",
]

a = Analysis(
    ["main.py"],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[],  # the logo, styles and fonts are generated in code - no data files needed
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={"matplotlib": {"backends": ["QtAgg", "Agg"]}},
    runtime_hooks=[],
    excludes=excludes,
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
    name="IntegralAreaCalculator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,          # --windowed
    disable_windowed_traceback=False,
    icon=str(ICON) if ICON.exists() else None,
)
