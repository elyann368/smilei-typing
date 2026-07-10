# -*- mode: python ; coding: utf-8 -*-
from __future__ import annotations

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_data_files


ROOT = Path(SPECPATH).resolve()
if not (ROOT / "smilei_inspector.py").exists():
    ROOT = ROOT.parent
if not (ROOT / "smilei_inspector.py").exists():
    raise SystemExit(f"Cannot locate project root from SPECPATH={SPECPATH!r}")

DATA_EXCLUDES = (
    "/__pycache__/",
    "/tests/",
    "/test/",
    "/testing/",
    "/sample_data/",
    ".pyc",
    ".pyo",
)

HIDDEN_IMPORT_EXCLUDES = (
    ".tests",
    ".testing",
    ".conftest",
    ".test_",
    "tests.",
    "test_",
    "scipy.datasets",
    "scipy.conftest",
    "scipy._lib._testutils",
    "scipy.linalg._testutils",
    "scipy.optimize._tstutils",
    "scipy.special._mptestutils",
    "scipy.special._testutils",
    "scipy.special._precompute",
    "scipy.ndimage._ctest",
    "scipy.ndimage._cytest",
    "numpy.conftest",
    "setuptools.tests",
    "setuptools._distutils.tests",
)


def _entry_path(entry):
    return str(entry[0]).replace("\\", "/").lower()


def _filter_datas(entries):
    return [entry for entry in entries if not any(token in _entry_path(entry) for token in DATA_EXCLUDES)]


def _filter_hiddenimports(names):
    kept = []
    for name in names:
        lowered = name.lower()
        if any(token in lowered for token in HIDDEN_IMPORT_EXCLUDES):
            continue
        kept.append(name)
    return kept


datas = [(str(ROOT / "assets" / "smilei_inspector_icon.png"), "assets")]
binaries = []
hiddenimports = ["matplotlib.backends.backend_agg"]

datas += _filter_datas(collect_data_files("matplotlib"))

for package_name in ("scipy", "pip", "setuptools"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package_name)
    datas += _filter_datas(package_datas)
    binaries += _filter_datas(package_binaries)
    hiddenimports += _filter_hiddenimports(package_hiddenimports)

excludes = list(HIDDEN_IMPORT_EXCLUDES) + [
    "IPython",
    "jupyter",
    "notebook",
    "pytest",
    "unittest.mock",
]


a = Analysis(
    [str(ROOT / "smilei_inspector.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={"matplotlib": {"backends": ["Agg"]}},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

icon_path = ROOT / "assets" / ("smilei_inspector.ico" if sys.platform == "win32" else "smilei_inspector.icns")

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="SmileiInspector",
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
    icon=[str(icon_path)],
)
