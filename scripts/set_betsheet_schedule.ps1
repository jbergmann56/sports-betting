# Apply the bet-sheet schedule setting (scripts\betsheet_schedule.json) to the Windows scheduled tasks.
# Owner setting 2026-12-22: bet sheets run only during each sport's regular season; NFL and NCAAFB once a day at
# 7:30 AM, NBA (and NHL, NCAABB when they get a task) at 7:00 AM and 4:30 PM. All times Central.
# Run in Windows PowerShell as yourself, not as Administrator:
#   powershell -ExecutionPolicy Bypass -File scripts\set_betsheet_schedule.ps1
# For each task listed in the JSON:
#   - season still to come or in progress: daily triggers at the listed times, from the later of today and the
#     season start, ending at 11:59 PM on the last regular-season day; the task is enabled.
#   - season over: the task is disabled (kept, not deleted). Run this again after updating the dates for a new season.
# Only triggers and the enabled state change; actions (the runtime) and settings are kept. Each task definition is
# saved first under data\backups\schedule-<stamp>\ (restore with -Rollback <folder>). Tasks not in the JSON (NBA
# closing observations, NHL overnight rehearsal) are not touched.
param([string]$Rollback, [string]$Repo = 'C:\Github\Sports-Betting',
      [string]$Settings = (Join-Path $PSScriptRoot 'betsheet_schedule.json'))
$ErrorActionPreference = 'Stop'
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'Expected Central time on this PC' }

if ($Rollback) {
    foreach ($xml in Get-ChildItem $Rollback -Filter 'task-*.xml') {
        $name = (Select-Xml -Path $xml.FullName -XPath '//*[local-name()="URI"]').Node.InnerText.TrimStart('\')
        Register-ScheduledTask -TaskName $name -Xml (Get-Content $xml.FullName -Raw) -Force | Out-Null
        Write-Host "Restored $name"
    }
    exit 0
}

$cfg = Get-Content $Settings -Raw | ConvertFrom-Json
if ($cfg.format -ne 'betsheet-schedule/1') { throw "unexpected settings format in $Settings" }
$today = (Get-Date).Date
$plan = [ordered]@{}
foreach ($sport in $cfg.sports.PSObject.Properties) {
    $s = $sport.Value
    $start = [datetime]::ParseExact($s.season.start, 'yyyy-MM-dd', $null)
    $end = [datetime]::ParseExact($s.season.end, 'yyyy-MM-dd', $null)
    foreach ($task in $s.tasks.PSObject.Properties) {
        $plan[$task.Name] = @{ Sport = $sport.Name; Start = $start; End = $end; Times = @($task.Value) }
    }
}

# Check first; change nothing if a task is running.
$found = [ordered]@{}
foreach ($name in $plan.Keys) {
    $t = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if (-not $t) { Write-Host "Not registered, skipped: $name"; continue }
    $waited = 0    # 2026-12-24: wait up to 5 minutes for a running task instead of stopping at once
    while ($t.State -eq 'Running' -and $waited -lt 60) { Start-Sleep 5; $waited++; $t = Get-ScheduledTask -TaskName $name }
    if ($t.State -eq 'Running') { throw "$name is still running after 5 minutes; try again when it finishes. Nothing was changed." }
    $found[$name] = $t
}
if ($found.Count -eq 0) { throw 'No bet-sheet task is registered; nothing to change' }

$stamp = Get-Date -Format 'yyyyMMddTHHmmss'
$backup = Join-Path $Repo "data\backups\schedule-$stamp"
New-Item -ItemType Directory -Path $backup | Out-Null
$i = 0
foreach ($name in $found.Keys) {
    $i++
    Export-ScheduledTask -TaskName $name | Set-Content -Encoding Unicode (Join-Path $backup "task-$i.xml")
}
Write-Host "Saved task definitions: $backup"

foreach ($name in $found.Keys) {
    $p = $plan[$name]
    $from = if ($p.Start -gt $today) { $p.Start } else { $today }
    $last = $p.End.AddDays(1).AddSeconds(-1)
    $triggers = foreach ($time in $p.Times) {
        $t = New-ScheduledTaskTrigger -Daily -At ([datetime]::ParseExact("$($from.ToString('yyyy-MM-dd')) $time", 'yyyy-MM-dd h:mm tt', $null))
        $t.EndBoundary = $last.ToString('yyyy-MM-ddTHH:mm:ss')
        $t
    }
    Set-ScheduledTask -TaskName $name -Trigger @($triggers) | Out-Null
    if ($today -gt $p.End) {
        Disable-ScheduledTask -TaskName $name | Out-Null
        Write-Host ("{0} ({1}): regular season ended {2}; task disabled" -f $name, $p.Sport, $p.End.ToString('yyyy-MM-dd'))
    } else {
        Enable-ScheduledTask -TaskName $name | Out-Null
        $info = Get-ScheduledTaskInfo -TaskName $name
        Write-Host ("{0} ({1}): {2} daily, {3} to {4}; next run {5}" -f $name, $p.Sport, ($p.Times -join ' and '),
            $from.ToString('yyyy-MM-dd'), $p.End.ToString('yyyy-MM-dd'), $info.NextRunTime)
    }
}
Write-Host "Rollback: powershell -ExecutionPolicy Bypass -File $PSCommandPath -Rollback $backup"
