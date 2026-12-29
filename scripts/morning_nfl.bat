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
rem After the run (2026-12-23); none of these change the run's exit code or write the run folder.
rem 1. Off-PC copy of the NFL run folders (adds/updates only, never deletes); skipped when G: is not available.
rem Disk preflight (2026-12-28): below the block threshold the copy is skipped, not half-written.
".venv\Scripts\python.exe" -m gambling.ops.disk data "NFL archive copy" >> "data\logs\morning_nfl.log" 2>&1
set DISK=%ERRORLEVEL%
if "%DISK%"=="3" echo [disk] NFL archive copy skipped>> "data\logs\morning_nfl.log"
if not "%DISK%"=="3" if exist "G:\My Drive\Analytics\Gambling" robocopy "data\daily\NFL" "G:\My Drive\Analytics\Gambling\run_archive\daily\NFL" /E /XO /R:1 /W:5 /NFL /NDL /NP >> "data\logs\nfl-checks.log"
rem 2. Read-only checks: re-verify the newest sealed run, and the seven-day schedule proof through yesterday.
if "%NFL_MODE%"=="scheduled" (
  echo ==== %DATE% %TIME% NFL checks ==== >> "data\logs\nfl-checks.log"
  ".venv\Scripts\python.exe" -m scripts.verify_nfl_run --latest --data data >> "data\logs\nfl-checks.log" 2>&1
  call echo verify_run exit %%ERRORLEVEL%% >> "data\logs\nfl-checks.log"
  ".venv\Scripts\python.exe" -m scripts.verify_nfl_schedule --data data --through yesterday --commit MAIN > "data\logs\nfl-phase10-latest.json" 2>&1
  call echo verify_schedule exit %%ERRORLEVEL%% >> "data\logs\nfl-checks.log"
  rem 3. Phase 15: audit each finished day without a report into the owner archive folder, outside data, and
  rem    keep its closeout index. Copies ~20 MB a day; skipped below 2 GB free.
  ".venv\Scripts\python.exe" -m scripts.nfl_operations daily data "%USERPROFILE%\Sports-Betting-Archives\nfl-phase15" >> "data\logs\nfl-checks.log" 2>&1
  call echo phase15_daily exit %%ERRORLEVEL%% >> "data\logs\nfl-checks.log"
)
exit /b %RC%
