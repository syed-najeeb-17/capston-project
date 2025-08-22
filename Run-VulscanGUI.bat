@echo off
setlocal

cd /d "%~dp0"

where python >nul 2>&1
if %errorlevel%==0 (
  python vulscan_gui.py
) else (
  echo Python not found in PATH. Trying py launcher...
  py -3 vulscan_gui.py
)

endlocal

