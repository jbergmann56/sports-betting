@echo off
rem Morning prep: record recent NBA finals and refresh look-back cash. Bovada lines are never captured;
rem the sheet is built later from the pasted board (see docs/operations/morning-routine.md).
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
