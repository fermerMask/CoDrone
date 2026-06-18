@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo CoDrone EDU JA Editor - Setup
echo ========================================

echo.
echo [1/5] Checking Python...
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. Please install Python 3.10 or later.
  pause
  exit /b 1
)
python --version

echo.
echo [2/5] Checking Node.js and npm...
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found. Please install Node.js LTS.
  pause
  exit /b 1
)
node -v
where npm.cmd >nul 2>nul
if errorlevel 1 (
  echo npm was not found. Please reinstall Node.js LTS.
  pause
  exit /b 1
)
npm.cmd -v

echo.
echo [3/5] Creating Python virtual environment...
if not exist "backend\.venv\Scripts\python.exe" (
  python -m venv backend\.venv
)
call backend\.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
if errorlevel 1 (
  echo Failed to install Python packages.
  pause
  exit /b 1
)

echo.
echo [4/5] Building frontend...
cd frontend
if not exist node_modules (
  npm.cmd install
  if errorlevel 1 (
    echo npm install failed.
    pause
    exit /b 1
  )
)
npm.cmd run build
if errorlevel 1 (
  echo Frontend build failed.
  pause
  exit /b 1
)
cd ..

echo.
echo [5/5] Creating desktop shortcut...
powershell -NoProfile -ExecutionPolicy Bypass -File tools\create_desktop_shortcut.ps1

echo.
echo Setup completed.
echo Use start_app.bat or the desktop shortcut to start the app.
echo.
pause
