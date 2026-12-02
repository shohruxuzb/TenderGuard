@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (set "PY=%~dp0.venv\Scripts\python.exe") else (set "PY=python")
echo === TenderGuard: collecting deals ===
"%PY%" collector\collect_deals.py > collect_log.txt 2>&1
type collect_log.txt
echo === Building data report ===
"%PY%" engine\profile_data.py >> collect_log.txt 2>&1
echo DONE >> collect_log.txt
echo Finished. You can close this window.
pause
