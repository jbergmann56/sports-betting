@echo off
rem NCAABB V4 bet sheet (champion as registered, migration 0016): Bovada capture, ingest, score, record.
rem Owner decision 2026-12-28: scheduled at 7:00 AM and 4:30 PM Central through the 2027-03-14 regular-season and
rem conference-tournament boundary (scripts\betsheet_schedule.json; scripts\register_ncaabb_task.ps1).
rem A scheduled run waits for a running NBA, NHL or NFL task so only one writes the database at a time.
rem Unsupported V5/T-Rank fields stay unavailable. Log: data\logs\morning_ncaabb.log. See docs/sports/ncaabb.md.
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
set "GAMBLING_RUN_MODE=manual"
if /i "%~1"=="scheduled" set "GAMBLING_RUN_MODE=scheduled"
echo ==== %DATE% %TIME% NCAABB %GAMBLING_RUN_MODE% ==== >> "data\logs\morning_ncaabb.log"
if /i "%~1"=="scheduled" powershell -NoProfile -Command "Start-Sleep 150; $n=0; while (((Get-ScheduledTask -TaskName 'Gambling NBA morning','Gambling NBA intraday','Gambling NFL','Gambling NHL morning' -ErrorAction SilentlyContinue | Where-Object State -eq 'Running') -ne $null) -and ($n -lt 60)) { Start-Sleep 30; $n++ }"
for /f %%D in ('powershell -NoProfile -Command "(Get-Date).ToString(\"yyyy-MM-dd\")"') do set "SLATE=%%D"
echo [ncaabb] slate %SLATE% >> "data\logs\morning_ncaabb.log"
".venv\Scripts\python.exe" -m gambling fetch --sports NCAABB >> "data\logs\morning_ncaabb.log" 2>&1
set RC=%ERRORLEVEL%
if not "%RC%"=="0" (
  echo [ncaabb] capture failed; no sheet from an older board >> "data\logs\morning_ncaabb.log"
  goto done
)
".venv\Scripts\python.exe" -m gambling ingest --all >> "data\logs\morning_ncaabb.log" 2>&1
".venv\Scripts\python.exe" -m gambling daily NCAABB --date %SLATE% >> "data\logs\morning_ncaabb.log" 2>&1
set RC=%ERRORLEVEL%
:done
echo exit %RC% >> "data\logs\morning_ncaabb.log"
exit /b %RC%
