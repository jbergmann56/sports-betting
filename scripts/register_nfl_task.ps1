# Register the "Gambling NFL" scheduled task (2026 regular season). Run as yourself, not as Administrator.
# Times are the PC's local time (Central). It scores and records only; it never places a wager.
$bat = Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\morning_nfl.bat'
if (-not (Test-Path $bat)) { throw "not found: $bat" }
$end = '2027-01-10T23:59:59'    # last regular-season day (Week 18, Jan 9-10, 2027)

# Owner setting 2026-12-22 (scripts\betsheet_schedule.json): NFL once a day at 7:30 AM Central, regular season only.
# A scheduled run waits for a running NBA task (morning_nfl.bat). set_betsheet_schedule.ps1 applies the setting.
$triggers = @(
    New-ScheduledTaskTrigger -Daily -At '7:30 AM'
)
foreach ($t in $triggers) { $t.EndBoundary = $end }
$action = New-ScheduledTaskAction -Execute $bat -Argument 'scheduled'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'Gambling NFL' -Action $action -Trigger $triggers -Settings $settings -Force | Out-Null
Get-ScheduledTaskInfo 'Gambling NFL' | Select-Object TaskName, NextRunTime
