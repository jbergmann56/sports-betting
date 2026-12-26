# Run once from the operational checkout as the interactive Windows user.
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$batch = Join-Path $base 'scripts\intraday_nba.bat'
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'This schedule requires Central time.' }
if (!(Test-Path -LiteralPath (Join-Path $base '.venv\Scripts\python.exe'))) { throw 'Missing model environment.' }
$action = New-ScheduledTaskAction -Execute $batch -WorkingDirectory $base
# Owner setting 2026-12-22 (scripts\betsheet_schedule.json): 7:00 AM (Gambling NBA morning) and 4:30 PM Central
# (this task), regular season only (through 2027-04-11).
$times = @(
    New-ScheduledTaskTrigger -Daily -At '4:30 PM'
)
foreach ($t in $times) { $t.EndBoundary = '2027-04-11T23:59:59' }
$settings = New-ScheduledTaskSettingsSet -WakeToRun -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'Gambling NBA intraday' -Action $action -Trigger $times -Settings $settings -Force
