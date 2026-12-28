@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Create the virtual environment first. See README.md.
 exit /b 1
)
".venv\Scripts\python.exe" -m radionette.app --skip-startup --capture-all screenshots\1920x1080 --window-size 1920x1080
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m radionette.app --skip-startup --capture-all screenshots\1920x720 --window-size 1920x720
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m radionette.app --screenshot screenshots\startup.png --capture-delay 6200 --window-size 1200x675
