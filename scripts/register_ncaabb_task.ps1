# Register the "Gambling NCAABB" scheduled task (NCAABB V4 bet sheet). Owner decision 2026-12-28: 7:00 AM and 4:30 PM
# Central through the last regular-season and conference-tournament day (scripts\betsheet_schedule.json).
# Run in Windows PowerShell as yourself, not as Administrator. Then run deploy_runtime_main.ps1 so the task runs from
# the same locked runtime worktree as NBA, NFL and NHL.
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$bat = Join-Path $base 'scripts\morning_ncaabb.bat'
if (-not (Test-Path $bat)) { throw "not found: $bat" }
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'Expected Central time on this PC' }
$cfg = Get-Content (Join-Path $PSScriptRoot 'betsheet_schedule.json') -Raw | ConvertFrom-Json
$s = $cfg.sports.NCAABB
$end = [datetime]::ParseExact($s.season.end, 'yyyy-MM-dd', $null).AddDays(1).AddSeconds(-1)
if ($end -lt (Get-Date)) { throw "NCAABB season ended $($s.season.end); update betsheet_schedule.json first" }
$triggers = foreach ($time in $s.tasks.'Gambling NCAABB') {
    $t = New-ScheduledTaskTrigger -Daily -At $time
    $t.EndBoundary = $end.ToString('yyyy-MM-ddTHH:mm:ss')
    $t
}
if (@($triggers).Count -ne 2) { throw 'expected the 7:00 AM and 4:30 PM times in betsheet_schedule.json' }
$action = New-ScheduledTaskAction -Execute $bat -Argument 'scheduled' -WorkingDirectory $base
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'Gambling NCAABB' -Action $action -Trigger @($triggers) -Settings $settings `
    -Description 'NCAABB V4 bet sheet, 7:00 AM and 4:30 PM Central through 2027-03-14 (owner decision 2026-12-28).' -Force | Out-Null
Get-ScheduledTaskInfo 'Gambling NCAABB' | Select-Object TaskName, NextRunTime
