@echo off
rem NHL data gate overnight rehearsal. Works on a copy only; never writes data\gambling.sqlite.
rem Scheduled by scripts\register_nhl_overnight_task.ps1 (2:00 AM). Waits if the NBA or NFL task is running.
rem Report: data\logs\nhl_overnight\<utc>\report.md. See docs/operations/morning-routine.md.
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
echo ==== %DATE% %TIME% NHL overnight rehearsal ==== >> "data\logs\nhl_overnight.log"
powershell -NoProfile -Command "$n=0; while (((Get-ScheduledTask -TaskName 'Gambling NBA morning','Gambling NFL' -ErrorAction SilentlyContinue | Where-Object State -eq 'Running') -ne $null) -and ($n -lt 60)) { Start-Sleep 30; $n++ }"
".venv\Scripts\python.exe" -m gambling.modeldata.nhl_overnight --db data\gambling.sqlite --runs-root "%USERPROFILE%\Documents\ChatGPT\Gambling\outputs" >> "data\logs\nhl_overnight.log" 2>&1
set RC=%ERRORLEVEL%
echo exit %RC% >> "data\logs\nhl_overnight.log"
exit /b %RC%
