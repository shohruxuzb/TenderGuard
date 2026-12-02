@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (set "PY=%~dp0.venv\Scripts\python.exe") else (set "PY=python")
title TenderGuard dashboard
echo Stopping any old TenderGuard server on port 8000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr "LISTENING"') do taskkill /F /PID %%a >nul 2>&1
echo === TenderGuard dashboard: http://localhost:8000 ===
echo Keep this window open while you use the dashboard. Close it to stop.
echo New deals are fetched automatically every day at 06:00 while it runs.
start "" /b cmd /c "timeout /t 6 >nul & start http://localhost:8000"
"%PY%" tenderguard.py serve --daily 06:00
pause
