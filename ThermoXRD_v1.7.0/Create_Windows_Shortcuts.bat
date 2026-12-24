@echo off
setlocal
cd /d "%~dp0"
set "THERMO_ROOT=%CD%"
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $r=$env:THERMO_ROOT; $w=New-Object -ComObject WScript.Shell; $desktop=[Environment]::GetFolderPath('DesktopDirectory'); $menu=Join-Path ([Environment]::GetFolderPath('Programs')) 'ThermoXRD'; New-Item -ItemType Directory -Force -Path $menu | Out-Null; foreach($a in @(@{Name='ThermoXRD'; Script='app.py'; Exe='dist\ThermoXRD\ThermoXRD.exe'; Icon='assets\thermoxrd.ico'},@{Name='ThermoXRD Batch Renamer'; Script='Batch_Renamer\renamer.py'; Exe='dist\ThermoXRD_Batch_Renamer\ThermoXRD_Batch_Renamer.exe'; Icon='assets\renamer.ico'})) { $exe=Join-Path $r $a.Exe; $py=Join-Path $r '.venv\Scripts\pythonw.exe'; if(Test-Path -LiteralPath $exe){ $target=$exe; $argLine=''; $work=Split-Path -Parent $exe } elseif(Test-Path -LiteralPath $py){ $target=$py; $argLine=([string][char]34)+(Join-Path $r $a.Script)+([string][char]34); $work=$r } else { throw 'Install ThermoXRD first.' }; foreach($folder in @($desktop,$menu)){ $link=$w.CreateShortcut((Join-Path $folder ($a.Name+'.lnk'))); $link.TargetPath=$target; $link.Arguments=$argLine; $link.WorkingDirectory=$work; $link.IconLocation=(Join-Path $r $a.Icon)+',0'; $link.Description=$a.Name; $link.Save() } }; Write-Host 'Desktop and Start menu shortcuts installed.'"
if errorlevel 1 (
  echo Shortcut creation failed. You can still run Launch_ThermoXRD.bat or the built EXE.
  exit /b 1
)
exit /b 0
