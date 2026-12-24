#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
PYTHON="${THERMO_PYTHON:-$PWD/.venv/bin/python}"
if [[ ! -x "$PYTHON" ]] && ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "Install first, or set THERMO_PYTHON to a Python with the required packages." >&2
  exit 1
fi
export MPLBACKEND=Agg
"$PYTHON" -B -m unittest -v test_core test_lab_formats test_linked_view test_panel_size test_wavelength_dialog test_export_layout test_temperature_dialog test_heatmap_selection
# Use a single test discovery path so renamer.py is importable.
PYTHONPATH="$PWD/Batch_Renamer${PYTHONPATH:+:$PYTHONPATH}" "$PYTHON" -B -m unittest discover -s Batch_Renamer -p 'test_renamer.py' -v
