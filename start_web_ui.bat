@echo off
cd /d "%~dp0"
echo ========================================
echo Crowd Intelligence System - Web UI
echo ========================================
echo.
echo Starting Flask backend server...
echo Access the web interface at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.
if exist "crowd_intel\venv_gpu\Scripts\python.exe" (
    "crowd_intel\venv_gpu\Scripts\python.exe" app.py
) else (
    python app.py
)
pause
