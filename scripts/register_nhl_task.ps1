# Register the "Gambling NHL morning" scheduled task (NHL V11 bet sheet; research, CHALLENGER, $0).
# Run in Windows PowerShell as yourself, not as Administrator. Times and season come from scripts\betsheet_schedule.json
# (owner setting 2026-12-22): 7:00 AM and 4:30 PM Central through the last regular-season day.
$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $PSScriptRoot
$bat = Join-Path $base 'scripts\morning_nhl.bat'
if (-not (Test-Path $bat)) { throw "not found: $bat" }
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'Expected Central time on this PC' }
$cfg = Get-Content (Join-Path $PSScriptRoot 'betsheet_schedule.json') -Raw | ConvertFrom-Json
$nhl = $cfg.sports.NHL
$end = [datetime]::ParseExact($nhl.season.end, 'yyyy-MM-dd', $null).AddDays(1).AddSeconds(-1)
$triggers = foreach ($time in $nhl.tasks.'Gambling NHL morning') {
    $t = New-ScheduledTaskTrigger -Daily -At $time
    $t.EndBoundary = $end.ToString('yyyy-MM-ddTHH:mm:ss')
    $t
}
$action = New-ScheduledTaskAction -Execute $bat -Argument 'scheduled' -WorkingDirectory $base
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 1)
Register-ScheduledTask -TaskName 'Gambling NHL morning' -Action $action -Trigger @($triggers) -Settings $settings -Force | Out-Null
Get-ScheduledTaskInfo 'Gambling NHL morning' | Select-Object TaskName, NextRunTime
