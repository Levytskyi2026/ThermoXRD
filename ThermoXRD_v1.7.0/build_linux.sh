#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -x .venv/bin/python ]]; then
  echo "Run bash install.sh first." >&2
  exit 1
fi
if ! command -v objdump >/dev/null; then
  echo "The Linux build requires binutils. Install it with: sudo apt-get install binutils" >&2
  exit 1
fi
.venv/bin/python -m pip install 'pyinstaller>=6.10,<7'
bash run_tests.sh
# Linux PyInstaller binaries depend on the target architecture and system libraries.
.venv/bin/python -m PyInstaller --noconfirm --clean --onedir --name ThermoXRD \
  --add-data "assets:assets" --add-data "sample_data:sample_data" --add-data "laboratory_examples:laboratory_examples" app.py
.venv/bin/python -m PyInstaller --noconfirm --clean --onedir --name ThermoXRD_Batch_Renamer --add-data "assets:assets" Batch_Renamer/renamer.py
echo "Build outputs:"
echo "  dist/ThermoXRD/ThermoXRD"
echo "  dist/ThermoXRD_Batch_Renamer/ThermoXRD_Batch_Renamer"
echo "Keep each whole dist folder intact. Run inside Ubuntu/WSL2 with WSLg."
