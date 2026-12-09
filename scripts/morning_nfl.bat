@echo off
rem NFL routine: refresh the nflverse schedule/results, capture Bovada, score this week's games.
rem Run Tuesday-Saturday morning, Sunday morning and before each Thursday/Sunday/Monday window
rem (see docs/operations/morning-routine.md). Log: data\logs\morning.log (outside Git).
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
echo ==== %DATE% %TIME% NFL ==== >> "data\logs\morning.log"
".venv\Scripts\python.exe" -m gambling morning NFL >> "data\logs\morning.log" 2>&1
set RC=%ERRORLEVEL%
echo exit %RC% >> "data\logs\morning.log"
exit /b %RC%
