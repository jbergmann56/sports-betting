# Register the "Gambling NFL" scheduled task (2026 regular season). Run as yourself, not as Administrator.
# Times are the PC's local time (Central). It scores and records only; it never places a wager.
$bat = Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\morning_nfl.bat'
if (-not (Test-Path $bat)) { throw "not found: $bat" }
$end = '2027-01-11T23:59:00'    # the day after the last scheduled Week 18 game

# Owner setting 2026-12-22: every sport's bet sheet runs at 7:00 AM and 4:30 PM Central, daily (game-window and
# one-off runs removed). A scheduled run waits for a running NBA task (morning_nfl.bat).
$triggers = @(
    New-ScheduledTaskTrigger -Daily -At '7:00 AM'
    New-ScheduledTaskTrigger -Daily -At '4:30 PM'
)
foreach ($t in $triggers) { $t.EndBoundary = $end }
$action = New-ScheduledTaskAction -Execute $bat -Argument 'scheduled'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'Gambling NFL' -Action $action -Trigger $triggers -Settings $settings -Force | Out-Null
Get-ScheduledTaskInfo 'Gambling NFL' | Select-Object TaskName, NextRunTime
