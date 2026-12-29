@echo off
rem Morning routine: record recent NBA finals, refresh look-back cash, capture Bovada lines, score and
rem write today's bet sheet (see docs/operations/morning-routine.md).
rem Scheduled with Windows Task Scheduler (see docs/operations/morning-routine.md).
rem Log: data\logs\morning.log (outside Git).
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
echo ==== %DATE% %TIME% ==== >> "data\logs\morning.log"
if /i "%~1"=="daily" (
  echo [nba-origin] daily>> "data\logs\morning.log"
) else (
  echo [nba-origin] manual>> "data\logs\morning.log"
)
".venv\Scripts\python.exe" -m gambling morning NBA >> "data\logs\morning.log" 2>&1
set RC=%ERRORLEVEL%
rem Off-PC copy of the run archive (adds/updates only, never deletes); skipped when G: is not available.
rem Disk preflight (2026-12-28): below the block threshold the copies and the backup are skipped, not half-written.
".venv\Scripts\python.exe" -m gambling.ops.disk data "NBA archive copy and database backup" >> "data\logs\morning.log" 2>&1
set DISK=%ERRORLEVEL%
if "%DISK%"=="3" echo [disk] archive copy and database backup skipped>> "data\logs\morning.log"
if not "%DISK%"=="3" if exist "G:\My Drive\Analytics\Gambling" (
  robocopy "data\daily" "G:\My Drive\Analytics\Gambling\run_archive\daily" /E /XO /R:1 /W:5 /NFL /NDL /NP >> "data\logs\morning.log"
  robocopy "data\captures" "G:\My Drive\Analytics\Gambling\run_archive\captures" /E /XO /R:1 /W:5 /NFL /NDL /NP >> "data\logs\morning.log"
  rem Database snapshot (backup API, integrity-checked, xz); keeps the newest 14.
  ".venv\Scripts\python.exe" -m gambling db backup --dest "G:\My Drive\Analytics\Gambling\db_backups" --keep 14 >> "data\logs\morning.log" 2>&1
)
echo exit %RC% >> "data\logs\morning.log"
".venv\Scripts\python.exe" -m gambling.pipeline.nba_certification --backup "G:\My Drive\Analytics\Gambling\run_archive" >> "data\logs\nba-certification.log" 2>&1
if errorlevel 1 exit /b 1
exit /b %RC%
