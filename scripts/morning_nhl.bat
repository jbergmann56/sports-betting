@echo off
rem NHL V11 bet sheet (research, CHALLENGER, $0): finals, schedule, PuckCast, Bovada capture, score, record.
rem Scheduled by scripts\register_nhl_task.ps1 at 7:00 AM and 4:30 PM Central during the regular season
rem (scripts\betsheet_schedule.json). A scheduled run waits for a running NBA or NFL task so only one writes the
rem database at a time. Log: data\logs\morning_nhl.log. See docs/sports/nhl.md (A).
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
set "GAMBLING_RUN_MODE=manual"
if /i "%~1"=="scheduled" set "GAMBLING_RUN_MODE=scheduled"
echo ==== %DATE% %TIME% NHL %GAMBLING_RUN_MODE% ==== >> "data\logs\morning_nhl.log"
if /i "%~1"=="scheduled" powershell -NoProfile -Command "Start-Sleep 90; $n=0; while (((Get-ScheduledTask -TaskName 'Gambling NBA morning','Gambling NBA intraday','Gambling NFL' -ErrorAction SilentlyContinue | Where-Object State -eq 'Running') -ne $null) -and ($n -lt 60)) { Start-Sleep 30; $n++ }"
".venv\Scripts\python.exe" -m gambling nhl morning --db data\gambling.sqlite >> "data\logs\morning_nhl.log" 2>&1
set RC=%ERRORLEVEL%
echo exit %RC% >> "data\logs\morning_nhl.log"
rem Certification watch (F): read-only structural check of the newest run; never changes the exit code.
for /f "delims=" %%R in ('dir /b /ad /o-n "data\daily\NHL\runs\*" 2^>nul') do (
  for /f "delims=" %%S in ('dir /b /ad /o-n "data\daily\NHL\runs\%%R\*" 2^>nul') do (
    ".venv\Scripts\python.exe" -m scripts.nhl_certify_run "data\daily\NHL\runs\%%R\%%S" >> "data\logs\nhl-checks.log" 2>&1
    goto certified
  )
)
:certified
exit /b %RC%
