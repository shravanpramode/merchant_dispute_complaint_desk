@echo off
REM ---------------------------------------------------------------------------
REM  Fendr: start the desk on this computer. Double-click this file.
REM  Prototype on synthetic data; no production users. Nothing leaves your laptop.
REM
REM  It opens two windows and keeps them running:
REM    1. "Fendr API"     - the desk's engine (rules, clocks, approvals), port 8000
REM    2. "Fendr web app" - the screens you click, port 3000
REM  Then it opens http://localhost:3000 in your browser.
REM  To stop the desk, close those two windows.
REM ---------------------------------------------------------------------------
cd /d "%~dp0"
title Fendr launcher

if not exist ".venv\Scripts\python.exe" goto no_python

if not exist "data\desk.db" (
  echo Building the demo data for the first time...
  ".venv\Scripts\python.exe" -m scripts.init_db
)

if not exist "web\node_modules" (
  echo Installing the web app's parts for the first time. This takes a few minutes...
  call npm --prefix web install
)

curl -s -o nul http://127.0.0.1:8000/v1/health
if errorlevel 1 (
  echo Starting the desk API...
  start "Fendr API - keep this window open" cmd /k ".venv\Scripts\python.exe -m uvicorn api.main:app"
) else (
  echo The desk API is already running on port 8000. Using it.
)

curl -s -o nul http://localhost:3000
if errorlevel 1 (
  echo Starting the web app...
  start "Fendr web app - keep this window open" cmd /k "npm --prefix web run dev"
  echo Waiting about 15 seconds for the web app to get ready...
  timeout /t 15 /nobreak >nul
) else (
  echo The web app is already running on port 3000.
)

echo Opening http://localhost:3000 in your browser.
start "" http://localhost:3000
echo.
echo Done. If the page says "can't be reached", wait 10 seconds and refresh.
echo You can close this small window now. Keep the two "keep this window open" windows open.
timeout /t 8 >nul
exit /b 0

:no_python
echo The project's Python environment - the .venv folder - is missing.
echo Ask Claude Code to set it up, then run this file again.
pause
exit /b 1
