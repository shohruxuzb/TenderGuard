@echo off
rem Registers a Windows scheduled task that runs the TenderGuard update every day at 06:00.
rem Remove it later with:  schtasks /Delete /TN TenderGuardDailyUpdate /F
cd /d "%~dp0"
schtasks /Create /TN TenderGuardDailyUpdate /SC DAILY /ST 06:00 /TR "\"%~dp0run_update.bat\"" /F
echo.
echo Done. The update now runs every day at 06:00 while this computer is on.
pause
