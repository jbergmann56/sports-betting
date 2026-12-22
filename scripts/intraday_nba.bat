@echo off
setlocal
cd /d "%~dp0.."
if not exist "data\logs" mkdir "data\logs"
echo ==== %DATE% %TIME% ==== >> "data\logs\nba-intraday.log"
".venv\Scripts\python.exe" -m gambling.pipeline.nba_intraday >> "data\logs\nba-intraday.log" 2>&1
set RC=%ERRORLEVEL%
echo exit %RC% >> "data\logs\nba-intraday.log"
exit /b %RC%
