@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo First run Install_and_Run.bat to install dependencies.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m unittest -v test_core test_lab_formats test_linked_view test_panel_size test_wavelength_dialog test_export_layout test_temperature_dialog test_heatmap_selection
if errorlevel 1 goto fail
pushd Batch_Renamer
"..\.venv\Scripts\python.exe" -m unittest -v test_renamer
if errorlevel 1 (
  popd
  goto fail
)
popd
pause
exit /b 0
:fail
echo Tests failed.
pause
exit /b 1
