#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$ROOT/.venv-macos"

python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install -e "$ROOT[app,build]"
"$VENV/bin/python" -m unittest discover -s "$ROOT/tests" -v

cd "$ROOT"
"$VENV/bin/python" -m PyInstaller \
  --noconfirm \
  --clean \
  --windowed \
  --name SmileiInspector \
  --icon "$ROOT/assets/smilei_inspector.icns" \
  --add-data "$ROOT/assets/smilei_inspector_icon.png:assets" \
  --collect-data matplotlib \
  --collect-all scipy \
  --collect-all pip \
  --collect-all setuptools \
  --exclude-module scipy.tests \
  --exclude-module scipy.conftest \
  --exclude-module numpy.tests \
  --exclude-module numpy.conftest \
  --exclude-module matplotlib.tests \
  --exclude-module matplotlib.testing \
  --exclude-module setuptools.tests \
  --exclude-module setuptools._distutils.tests \
  --hidden-import matplotlib.backends.backend_agg \
  smilei_inspector.py

echo "Built: $ROOT/dist/SmileiInspector.app"
