@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo CoDrone EDU JA Editor - Release Build
echo ========================================
echo.
echo Run this only on the build PC.
echo The generated dist\CoDroneEduJaEditor folder can run on PCs without Python or Node.js.
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found. The build PC requires Python 3.10 or later.
  pause
  exit /b 1
)
python --version

where node >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found. The build PC requires Node.js LTS.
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
echo [1/5] Installing frontend dependencies...
cd frontend
if not exist node_modules (
  npm.cmd install
  if errorlevel 1 (
    echo npm install failed.
    pause
    exit /b 1
  )
)

echo.
echo [2/5] Building frontend...
npm.cmd run build
if errorlevel 1 (
  echo Frontend build failed.
  pause
  exit /b 1
)
cd ..

echo.
echo [3/5] Creating build Python virtual environment...
if not exist ".buildvenv\Scripts\python.exe" (
  python -m venv .buildvenv
)
call .buildvenv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
pip install pyinstaller
if errorlevel 1 (
  echo Failed to install Python packages.
  pause
  exit /b 1
)

echo.
echo [4/5] Building executable with PyInstaller...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
pyinstaller --noconfirm packaging\CoDroneEduJaEditor.spec
if errorlevel 1 (
  echo PyInstaller build failed.
  pause
  exit /b 1
)

echo.
echo [5/5] Adding release files...
copy README_END_USER.md dist\CoDroneEduJaEditor\README_END_USER.txt >nul
copy release_tools\CreateDesktopShortcut.bat dist\CoDroneEduJaEditor\CreateDesktopShortcut.bat >nul
copy release_tools\StopCoDroneEditor.bat dist\CoDroneEduJaEditor\StopCoDroneEditor.bat >nul

powershell -NoProfile -ExecutionPolicy Bypass -Command "Compress-Archive -Path 'dist\CoDroneEduJaEditor' -DestinationPath 'CoDroneEduJaEditor-release.zip' -Force"

echo.
echo ========================================
echo Build completed.
echo Release files:
echo   dist\CoDroneEduJaEditor\CoDroneEduJaEditor.exe
echo   CoDroneEduJaEditor-release.zip
echo ========================================
echo.
pause
