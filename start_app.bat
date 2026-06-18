@echo off
cd /d "%~dp0"

if not exist "backend\.venv\Scripts\python.exe" (
  echo Setup has not been completed. Please run setup_windows.bat first.
  pause
  exit /b 1
)

if not exist "frontend\dist\index.html" (
  echo Frontend build was not found. Please run setup_windows.bat first.
  pause
  exit /b 1
)

echo Starting CoDrone EDU JA Editor...
echo Close the server window to stop the app.

start "CoDrone EDU Local Server" cmd /k "cd /d %~dp0 && backend\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --app-dir backend"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8000"
