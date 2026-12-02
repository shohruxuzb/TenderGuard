@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (set "PY=%~dp0.venv\Scripts\python.exe") else (set "PY=python")
echo === TenderGuard: rules + ML layer + benchmark (about 1 min) ===
"%PY%" tenderguard.py score > engine_log.txt 2>&1
echo Done. See docs\top_risks.md, docs\benchmark.md and engine_log.txt
pause
