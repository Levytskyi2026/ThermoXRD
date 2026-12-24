#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
if [[ ! -x .venv/bin/python ]]; then
  echo "Install first: bash install.sh" >&2; exit 1
fi
# XDG desktop entries; use absolute paths and escape double-quoted Exec args.
python3 - "$PWD" <<'PY'
from pathlib import Path
import os,sys
root=Path(sys.argv[1])
folder=Path(os.environ.get("XDG_DATA_HOME",Path.home()/".local/share"))/"applications"
folder.mkdir(parents=True,exist_ok=True)
def quote(arg):
    return '"'+str(arg).replace("\\","\\\\").replace('"','\\"').replace('$','\\$').replace('`','\\`').replace('%','%%')+'"'
for file,name,launcher in [
    ("thermoxrd-v1.3.desktop","ThermoXRD 1.3","launch.sh"),
    ("thermoxrd-renamer-v1.3.desktop","ThermoXRD Batch Renamer 1.2","launch_renamer.sh")
]:
    text="[Desktop Entry]\nType=Application\nName="+name+"\nExec=/bin/bash "+quote(root/launcher)+"\nIcon="+str(root/"assets"/("thermoxrd.png" if launcher=="launch.sh" else "renamer.png"))+"\nTerminal=false\nCategories=Science;Education;\n"
    target=folder/file
    if target.exists() and target.read_text()!=text:
        raise SystemExit(f"Desktop entry already exists with different content: {target}. Review it before replacing.")
    target.write_text(text)
    print("Registered",target)
PY
echo "Desktop entries installed. WSLg may expose them in the Windows Start menu after refresh."
