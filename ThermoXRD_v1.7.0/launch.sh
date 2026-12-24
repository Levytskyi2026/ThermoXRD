#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -x .venv/bin/python ]]; then
  echo "ThermoXRD is not installed. Run: bash install.sh" >&2
  exit 1
fi
if [[ -z "${DISPLAY:-}" ]]; then
  cat >&2 <<'EOF'
No X11 display is available. For WSL2, enable/update WSLg from Windows
PowerShell (wsl --update), restart WSL (wsl --shutdown), reopen Ubuntu,
and try again. WSLg normally configures DISPLAY automatically.
EOF
  exit 1
fi
# Tk uses X11, which WSLg supplies through XWayland.
export MPLBACKEND=TkAgg
exec .venv/bin/python app.py "$@"
