@echo off
rem NFL routine: refresh the nflverse schedule/results, capture Bovada, score this week's games.
rem Scheduled by scripts\register_nfl_task.ps1, which passes "scheduled": the run then waits for the NBA tasks (morning, intraday) to
rem finish (up to 30 minutes), so the two never write the database together. Run by hand it starts at once.
rem See docs/operations/morning-routine.md. Log: data\logs\morning_nfl.log (outside Git; not shared with NBA).
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
set "NFL_MODE=manual"
if /i "%~1"=="scheduled" set "NFL_MODE=scheduled"
echo ==== %DATE% %TIME% NFL %NFL_MODE% ==== >> "data\logs\morning_nfl.log"
if /i "%~1"=="scheduled" powershell -NoProfile -Command "Start-Sleep 60; $n=0; while (((Get-ScheduledTask -TaskName 'Gambling NBA morning','Gambling NBA intraday' -ErrorAction SilentlyContinue | Where-Object State -eq 'Running') -ne $null) -and ($n -lt 60)) { Start-Sleep 30; $n++ }"
".venv\Scripts\python.exe" -m gambling morning NFL >> "data\logs\morning_nfl.log" 2>&1
set RC=%ERRORLEVEL%
echo exit %RC% >> "data\logs\morning_nfl.log"
exit /b %RC%
