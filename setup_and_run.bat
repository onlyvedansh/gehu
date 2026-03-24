@echo off
echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo    LSTM Market Predictor — Setup Script (Windows)
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.9+ from https://python.org
    pause
    exit /b 1
)

for /f "tokens=2" %%v in ('python --version 2^>^&1') do echo Python %%v detected

:: Create virtual environment
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate
call venv\Scripts\activate.bat
echo Virtual environment activated

:: Install dependencies
echo Installing dependencies (this may take several minutes)...
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo Dependencies installed

:: Create media directories
if not exist "media\datasets" mkdir media\datasets
if not exist "media\models" mkdir media\models

:: Migrate
echo Setting up database...
python manage.py makemigrations predictor --noinput
python manage.py migrate --noinput
echo Database ready

echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo    Setup complete! Starting at http://127.0.0.1:8000
echo    Press Ctrl+C to stop the server
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

python manage.py runserver
pause
