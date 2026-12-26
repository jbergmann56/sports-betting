# Install only after the NBA runtime is promoted. Never alter the betsheet triggers.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$nba = (Get-Content "$PSScriptRoot\betsheet_schedule.json" -Raw | ConvertFrom-Json).sports.NBA
$task = Get-ScheduledTask -TaskName 'Gambling NBA morning'
if ($task.Actions[0].Execute -ne (Join-Path $root 'scripts\morning_nba.bat')) { throw 'Run from deployed NBA checkout' }
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'Expected Central time' }
$triggers = foreach ($time in $nba.times) {
    $at = [datetime]::ParseExact($time,'h:mm tt',[cultureinfo]::InvariantCulture).AddMinutes(-15)
    $t = New-ScheduledTaskTrigger -Daily -At $at
    $t.EndBoundary = $nba.season.end + 'T23:59:59'
    $t
}
$action = New-ScheduledTaskAction -Execute (Join-Path $root '.venv\Scripts\python.exe') -WorkingDirectory $root -Argument '-B -m gambling.pipeline.nba_forecastcard'
$settings = New-ScheduledTaskSettingsSet -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Minutes 3) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName 'Gambling NBA Forecast Card' -Action $action -Trigger $triggers -Settings $settings -Principal $task.Principal -Description 'Capture pregame NBA comparison evidence only. No scoring or recording of bets.'
