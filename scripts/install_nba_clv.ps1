# Install from the operational checkout. A timer tick only fetches when a recorded tip is near.
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$python = Join-Path $base '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $python)) { throw 'Missing model environment.' }
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'Expected Central time.' }
$start = (Get-Date).Date.AddMinutes(2)
while ($start -le (Get-Date)) { $start = $start.AddMinutes(5) }
$trigger = New-ScheduledTaskTrigger -Once -At $start -RepetitionInterval (New-TimeSpan -Minutes 5)
$action = New-ScheduledTaskAction -Execute $python -Argument '-B -m gambling.pipeline.nba_clv' -WorkingDirectory $base
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 4) `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
Register-ScheduledTask -TaskName 'Gambling NBA closing observations' -Action $action -Trigger $trigger -Settings $settings
