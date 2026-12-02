@echo off
cd /d "%~dp0"
echo === TenderGuard: rules engine ===
python engine\red_flags.py > engine_log.txt 2>&1
echo === TenderGuard: ML layer + benchmark (about 1 min) ===
python engine\ml_layer.py >> engine_log.txt 2>&1
echo Done. See docs\top_risks.md, docs\benchmark.md and engine_log.txt
pause
