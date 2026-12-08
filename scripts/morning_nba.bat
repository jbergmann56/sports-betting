@echo off
rem Morning routine: record recent NBA finals, capture Bovada, score today's slate.
rem Scheduled with Windows Task Scheduler (see docs/operations/morning-routine.md).
rem Log: data\logs\morning.log (outside Git).
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
echo ==== %DATE% %TIME% ==== >> "data\logs\morning.log"
".venv\Scripts\python.exe" -m gambling morning NBA >> "data\logs\morning.log" 2>&1
set RC=%ERRORLEVEL%
echo exit %RC% >> "data\logs\morning.log"
exit /b %RC%
