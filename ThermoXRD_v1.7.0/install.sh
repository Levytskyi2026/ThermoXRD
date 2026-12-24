#!/usr/bin/env bash
# Install into an isolated environment; never run the app with sudo.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
skip_apt=0
case "${1:-}" in
  "") ;;
  --skip-apt) skip_apt=1 ;;
  *) echo "Usage: bash install.sh [--skip-apt]" >&2; exit 2 ;;
esac
if (( skip_apt == 0 )); then
  if ! command -v apt-get >/dev/null; then
    echo "This installer expects Ubuntu/Debian. Install Python, venv and Tk manually, then use --skip-apt." >&2
    exit 1
  fi
  if (( EUID == 0 )); then
    apt-get update
    apt-get install -y python3 python3-venv python3-tk
  else
    sudo apt-get update
    sudo apt-get install -y python3 python3-venv python3-tk
  fi
fi
python3 -c 'import sys, tkinter; assert sys.version_info >= (3,10), "Python 3.10+ required"'
if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -c 'import numpy, matplotlib, tkinter; print("Dependencies ready:", numpy.__version__, matplotlib.__version__)'
echo "Installation complete. Run: bash launch.sh"
