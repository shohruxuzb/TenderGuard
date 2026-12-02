@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (set "PY=%~dp0.venv\Scripts\python.exe") else (set "PY=python")
echo === TenderGuard: lot details (region, procedure, product) ===
echo Risky deals first, then one deal per buyer so every buyer gets a region.
echo About 1 request per second; you can close this window and run it again later, it resumes.
"%PY%" tenderguard.py details --max 8000 --customers
pause
