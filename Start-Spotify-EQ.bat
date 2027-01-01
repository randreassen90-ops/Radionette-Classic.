@echo off
setlocal
cd /d "%~dp0"
set "SOLOIST_EXE=%LOCALAPPDATA%\Radionette\Soloist\soloist.exe"
if not exist "%SOLOIST_EXE%" if exist "%~dp0tmp\spotify-soloist\program\soloist.exe" set "SOLOIST_EXE=%~dp0tmp\spotify-soloist\program\soloist.exe"
if not exist "%SOLOIST_EXE%" (
  echo Finn soloist.exe som du har lastet ned fra Spotify.
  set /p "SOLOIST_EXE=Lim inn full sti til soloist.exe: "
)
if not exist "%SOLOIST_EXE%" (
  echo Fant ikke soloist.exe. Kontroller banen og prov igjen.
  pause
  exit /b 1
)
if not exist "%~dp0.venv\Scripts\python.exe" (
  echo Radionette-miljoet mangler. Installer appen forst.
  pause
  exit /b 1
)
"%~dp0.venv\Scripts\python.exe" -m radionette.soloist_launcher "%SOLOIST_EXE%"
pause
