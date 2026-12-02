@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (set "PY=%~dp0.venv\Scripts\python.exe") else (set "PY=python")
echo === TenderGuard: download the whole history and score it (about 15 min) ===
"%PY%" tenderguard.py update --full > collect_log.txt 2>&1
type collect_log.txt
echo Finished. You can close this window.
pause
