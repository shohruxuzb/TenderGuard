@echo off
cd /d "%~dp0"
if exist "%~dp0.venv\Scripts\python.exe" (set "PY=%~dp0.venv\Scripts\python.exe") else (set "PY=python")
echo === TenderGuard: rules engine ===
"%PY%" engine\red_flags.py > engine_log.txt 2>&1
echo === TenderGuard: ML layer + benchmark (about 1 min) ===
"%PY%" engine\ml_layer.py >> engine_log.txt 2>&1
echo Done. See docs\top_risks.md, docs\benchmark.md and engine_log.txt
pause
