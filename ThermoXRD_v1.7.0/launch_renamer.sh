#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ -z "${DISPLAY:-}" ]]; then
  echo "No X11 display available. Enable WSLg before launching the renamer." >&2
  exit 1
fi
if [[ -x .venv/bin/python ]]; then
  exec .venv/bin/python Batch_Renamer/renamer.py "$@"
fi
exec python3 Batch_Renamer/renamer.py "$@"
