@echo off
cd /d "%~dp0"
echo === TenderGuard: collecting deals ===
python collector\collect_deals.py > collect_log.txt 2>&1
type collect_log.txt
echo === Building data report ===
python engine\profile_data.py >> collect_log.txt 2>&1
echo DONE >> collect_log.txt
echo Finished. You can close this window.
pause
