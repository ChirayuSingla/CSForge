@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo CSForge needs its one-time setup. Run scripts\setup.ps1 first.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" "scripts\open-local.py"
if errorlevel 1 pause
