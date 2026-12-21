
@echo off
title DocuAI Launcher

cd /d "%~dp0"

echo ========================================
echo       Starting DocuAI Application
echo ========================================

if not exist ".venv311\Scripts\python.exe" (
    echo ERROR: Python 3.11 virtual environment not found.
    pause
    exit /b 1
)

echo.
echo [1/2] Starting FastAPI Backend...

start "DocuAI Backend" powershell -NoExit -Command "Set-Location -LiteralPath '%~dp0'; & '.\.venv311\Scripts\python.exe' -m uvicorn backend.main:app --host 127.0.0.1 --port 8011 --reload"

echo Waiting for backend to become available...

powershell -NoProfile -Command "$deadline=(Get-Date).AddSeconds(60); do { $c=New-Object System.Net.Sockets.TcpClient; try { $c.Connect('127.0.0.1',8011); $ok=$c.Connected } catch { $ok=$false } finally { $c.Dispose() }; if (-not $ok) { Start-Sleep -Seconds 1 } } while (-not $ok -and (Get-Date) -lt $deadline); if (-not $ok) { exit 1 }"

if errorlevel 1 (
    echo ERROR: Backend did not start within 60 seconds.
    echo Check the DocuAI Backend terminal for errors.
    pause
    exit /b 1
)

echo.
echo [2/2] Starting Streamlit Frontend...

start "DocuAI Frontend" powershell -NoExit -Command "Set-Location -LiteralPath '%~dp0'; & '.\.venv311\Scripts\python.exe' -m streamlit run frontend/app.py"

echo.
echo ========================================
echo DocuAI startup commands completed!
echo ========================================
echo Frontend: http://localhost:8503
echo Backend:  http://127.0.0.1:8011/docs
echo.
pause
