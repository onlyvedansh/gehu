@echo off
:: ═══════════════════════════════════════════════════════════════
::   LSTM Market Predictor — Windows Auto Deploy
:: ═══════════════════════════════════════════════════════════════

set APP_NAME=lstm-predictor
set PORT=8000

echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo    LSTM Market Predictor — Auto Deploy (Windows)
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

:: [1] Check Docker
echo [1/5] Checking Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker not found. Install from https://docker.com
    pause & exit /b 1
)
echo [OK] Docker found
echo.

:: [2] Cleanup old
echo [2/5] Cleaning up old containers...
docker stop %APP_NAME% >nul 2>&1
docker rm   %APP_NAME% >nul 2>&1
echo [OK] Clean
echo.

:: [3] Build
echo [3/5] Building Docker image (first run ~5 min)...
docker build -t %APP_NAME% .
echo [OK] Image built
echo.

:: [4] Run
echo [4/5] Starting container on port %PORT%...
docker run -d ^
    --name %APP_NAME% ^
    -p %PORT%:%PORT% ^
    -v "%cd%/media:/app/media" ^
    --restart unless-stopped ^
    %APP_NAME%

timeout /t 8 /nobreak >nul
echo [OK] Container started
echo.

:: [5] Tunnel via SSH (requires OpenSSH — built into Windows 10+)
echo [5/5] Opening public tunnel...
echo.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo   Local  : http://localhost:%PORT%
echo   Public : URL will appear below — share with friends!
echo   Close this window to STOP the server.
echo ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
echo.

ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=60 -R 80:localhost:%PORT% serveo.net

:: When SSH exits, stop Docker too
docker stop %APP_NAME% >nul 2>&1
echo.
echo [OK] Server stopped.
pause
