@echo off
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (
  python -m venv backend\.venv
)
call backend\.venv\Scripts\activate.bat
pip install -r backend\requirements.txt
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000 --app-dir backend
pause
