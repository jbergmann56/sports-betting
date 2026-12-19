# Run once from the operational checkout as the interactive Windows user.
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$batch = Join-Path $base 'scripts\intraday_nba.bat'
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'This schedule requires Central time.' }
if (!(Test-Path -LiteralPath (Join-Path $base '.venv\Scripts\python.exe'))) { throw 'Missing model environment.' }
$action = New-ScheduledTaskAction -Execute $batch -WorkingDirectory $base
$times = @(
    New-ScheduledTaskTrigger -Daily -At '12:00 PM'
    New-ScheduledTaskTrigger -Daily -At '5:00 PM'
)
$settings = New-ScheduledTaskSettingsSet -WakeToRun -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'Gambling NBA intraday' -Action $action -Trigger $times -Settings $settings -Force
