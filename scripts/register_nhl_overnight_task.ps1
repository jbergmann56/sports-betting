# Register the "Gambling NHL overnight rehearsal" scheduled task. Run as yourself, not as Administrator.
# It copies data\gambling.sqlite and works only on the copy: pins archived NHL V11 run folders, verifies them, runs the
# NHL data gate and sync reconcile, and writes data\logs\nhl_overnight\<utc>\report.md. It never writes the live
# database and never places a wager. Default: once, tonight at 2:00 AM. Pass -Daily to repeat every night.
param([switch]$Daily, [string]$At = '2:00 AM')
$bat = Join-Path (Split-Path -Parent $PSScriptRoot) 'scripts\nhl_overnight.bat'
if (-not (Test-Path $bat)) { throw "not found: $bat" }
if ($Daily) { $trigger = New-ScheduledTaskTrigger -Daily -At $At }
else {
    $when = [datetime]::Today.AddDays(1).Add(([datetime]$At).TimeOfDay)
    if ((Get-Date).Hour -lt 2) { $when = [datetime]::Today.Add(([datetime]$At).TimeOfDay) }
    $trigger = New-ScheduledTaskTrigger -Once -At $when
}
$action = New-ScheduledTaskAction -Execute $bat
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Hours 2)
Register-ScheduledTask -TaskName 'Gambling NHL overnight rehearsal' -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
Get-ScheduledTaskInfo 'Gambling NHL overnight rehearsal' | Select-Object TaskName, NextRunTime
