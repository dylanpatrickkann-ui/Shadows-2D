@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python tools\room_editor\server.py
) else (
  py -3 tools\room_editor\server.py
)
pause
