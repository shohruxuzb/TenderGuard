@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (set "PY=%~dp0.venv\Scripts\python.exe") else (set "PY=python")
echo === TenderGuard: daily update (new deals + re-score) ===
"%PY%" tenderguard.py update
echo Exit code %ERRORLEVEL%. Details: logs\tenderguard.log
