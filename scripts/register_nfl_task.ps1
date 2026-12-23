# Register the "Gambling NFL" scheduled task (2026 regular season). Run as yourself, not as Administrator.
# Times are the PC's local time (Central). It scores and records only; it never places a wager.
$bat = Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\morning_nfl.bat'
if (-not (Test-Path $bat)) { throw "not found: $bat" }
$end = '2027-01-11T23:59:00'    # the day after the last scheduled Week 18 game

$triggers = @(
    New-ScheduledTaskTrigger -Daily -At '7:30 AM'                                 # after the 7:00 NBA run
    New-ScheduledTaskTrigger -Weekly -DaysOfWeek Thursday, Monday -At '6:15 PM'   # 7:15 PM kickoff
    New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At '11:00 AM'            # noon games
    New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At '2:15 PM'             # 3:05 and 3:25 PM games
    New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At '6:15 PM'             # 7:20 PM game
)
foreach ($t in $triggers) { $t.EndBoundary = $end }
# Saturday Week 15, Christmas Day and Saturday Week 16 games (12/26 3:30 and 7:00 PM, added 2026-12-22).
# Week 18 kickoffs are set after Week 17: recheck around 2027-01-04 and add any Saturday 1/9 slots.
foreach ($when in '2026-12-19 15:00', '2026-12-19 18:15', '2026-12-25 11:00', '2026-12-25 14:30', '2026-12-25 18:15',
                  '2026-12-26 14:30', '2026-12-26 18:00') {
    $triggers += New-ScheduledTaskTrigger -Once -At ([datetime]$when)
}
$action = New-ScheduledTaskAction -Execute $bat -Argument 'scheduled'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'Gambling NFL' -Action $action -Trigger $triggers -Settings $settings -Force | Out-Null
Get-ScheduledTaskInfo 'Gambling NFL' | Select-Object TaskName, NextRunTime
