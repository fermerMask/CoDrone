@echo off
echo Stopping local server on 127.0.0.1:8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr "LISTENING"') do (
  taskkill /F /PID %%a
)
echo Done.
pause
