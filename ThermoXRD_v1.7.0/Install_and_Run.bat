@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>nul
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3 -m venv .venv
  )
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
call Create_Windows_Shortcuts.bat
if errorlevel 1 pause
start "" ".venv\Scripts\pythonw.exe" "%CD%\app.py"
exit /b 0
:fail
echo Installation or startup failed. Install 64-bit Python 3.11 or 3.12 with Tcl/Tk, then retry.
pause
exit /b 1
