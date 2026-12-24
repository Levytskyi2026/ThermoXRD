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
".venv\Scripts\python.exe" -m pip install -r requirements.txt "pyinstaller>=6.10,<7"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m unittest -v test_core test_lab_formats test_linked_view test_panel_size test_wavelength_dialog test_export_layout test_temperature_dialog test_heatmap_selection
if errorlevel 1 goto fail
pushd Batch_Renamer
"..\.venv\Scripts\python.exe" -m unittest -v test_renamer
if errorlevel 1 (
  popd
  goto fail
)
popd
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --windowed --onedir --name ThermoXRD --icon assets\thermoxrd.ico --add-data "assets;assets" --add-data "sample_data;sample_data" --add-data "laboratory_examples;laboratory_examples" app.py
if errorlevel 1 goto fail
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --windowed --onedir --name ThermoXRD_Batch_Renamer --icon assets\renamer.ico --add-data "assets;assets" Batch_Renamer\renamer.py
if errorlevel 1 goto fail
call Create_Windows_Shortcuts.bat
if errorlevel 1 echo Executables built; shortcuts were not created.
echo Build complete. Open dist\ThermoXRD\ThermoXRD.exe.
echo Keep the entire dist\ThermoXRD folder together.
pause
exit /b 0
:fail
echo Build failed. Review the error above.
pause
exit /b 1
