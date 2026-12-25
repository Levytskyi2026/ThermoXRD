# Linux / WSL2 installation

ThermoXRD is a local Python/Tk application. Use Ubuntu 22.04/24.04 or another compatible Debian-family Linux with Python 3.10+ and a working graphical display. For WSL2, WSLg provides GUI support. The following commands are entered in the **Ubuntu terminal**, not Windows PowerShell, unless indicated.

## Extract the archive

Download the Linux source archive to Windows. If it is in the usual Windows Downloads folder, substitute your Windows user folder name below:

```bash
cd ~
tar -xzf "/mnt/c/Users/YOUR_WINDOWS_USERNAME/Downloads/ThermoXRD_v1.8.2_Stable_Linux_WSL2_Source.tar.gz"
cd ~/ThermoXRD_v1.8.2
```

If already extracted in your Linux home directory, just use the last command. Confirm that `ls` shows app.py, install.sh and requirements.txt. Keep the installation on the Linux filesystem rather than creating a virtual environment on /mnt/c.

## Install and launch

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-tk
bash install.sh --skip-apt
bash launch.sh
```

The author previously exercised the manual dependency step and installer under WSL2 for v1.7, and confirmed successful operation of v1.8.1 on WSL2 Ubuntu on 25 December 2026. Enter the Ubuntu sudo password when requested; no characters are echoed. Sudo is needed for system dependencies only. Do not use sudo with the application or pip.

If the installer fails, bypass it:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Internet access is required for initial package installation. The software runs locally after installation. Subsequent launch: `cd ~/ThermoXRD_v1.8.2 && bash launch.sh`.

## Batch Renamer, desktop icons, Linux build and tests

```bash
bash launch_renamer.sh
bash register_desktop.sh
bash run_tests.sh
```

Optional Linux native build: install binutils if needed (`sudo apt install binutils`), then run `bash build_linux.sh`. Keep each full dist directory together. Build on a compatible target distribution/architecture; these are Linux executables, not Windows EXEs. No precompiled binary is included.

## Troubleshooting

- If the command is not found, check the working directory using `pwd` and `ls` and use the exact form `bash install.sh` or `bash install.sh --skip-apt`.
- If no GUI appears and `echo "$DISPLAY"` is empty, check WSL version and WSLg availability. From Windows PowerShell, `wsl -l -v` checks distribution version and `wsl --update` updates WSL; after saving work, `wsl --shutdown` restarts all running distributions. Reopen Ubuntu and try again. See Microsoft WSL GUI application documentation at https://learn.microsoft.com/en-us/windows/wsl/tutorials/gui-apps.
- Windows measurements may be imported from /mnt/c or other mounted drives.
- If tkinter is unavailable, install python3-tk for your system Python. Use the isolated virtual environment rather than system pip.
- System fonts may differ from Windows; inspect exported scientific figures.

For scientific operation, see SCIENTIFIC_MANUAL.md. Both platforms share the same source.

Figure export: choose the format in the first dialog, then the filename. A mismatched suffix is corrected only after confirmation; the status bar reports the actual format.

The author approved the export-format corrective release on 25 December 2026.
