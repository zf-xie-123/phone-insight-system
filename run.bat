@echo off
cd /d "%~dp0backend"

echo ========================================
echo    Phone Insight System
echo ========================================
echo.

echo [1/3] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found! Please install Python 3.8+
    pause
    exit /b 1
)
echo OK
echo.

echo [2/3] Installing dependencies...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo WARNING: Some issues with dependencies, but continue...
)
echo.

echo [3/3] Starting service...
echo.
echo ========================================
echo    Service Started!
echo ========================================
echo.
echo Access URLs:
echo   - Main App: http://localhost:8000
echo   - API Docs: http://localhost:8000/docs
echo.
echo Press Ctrl+C to stop
echo ========================================
echo.

python -m app.main

pause
