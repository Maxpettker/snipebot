@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
py scanner.py
echo.
echo Finished. Press any key to close.
pause >nul
