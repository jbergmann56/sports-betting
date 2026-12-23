# Bet-sheet schedule for every sport (owner setting 2026-12-22): 7:00 AM and 4:30 PM Central, daily.
# Run in Windows PowerShell as yourself, not as Administrator:
#   powershell -ExecutionPolicy Bypass -File scripts\set_betsheet_schedule.ps1
# Changes only the triggers of the existing bet-sheet tasks; their actions (which runtime they run) and settings are
# kept. Each task definition is saved first under data\backups\schedule-<stamp>\ (restore with -Rollback <folder>).
#   Gambling NBA morning      7:00 AM   (morning NBA: finals, look-back cash, capture, sheet)
#   Gambling NBA intraday     4:30 PM   (fresh capture and sheet; was noon and 5:00 PM)
#   Gambling NFL              7:00 AM and 4:30 PM daily through 2027-01-11 (was 7:30 AM plus game-window and one-off
#                             runs); waits for a running NBA task so the two never write the database together
#   Gambling NCAAFB morning   7:00 AM and 4:30 PM daily through 2027-01-27 (was 7:00 AM)
# Not changed: Gambling NBA closing observations (closing-line capture near tip-off, not a bet sheet) and the NHL
# overnight rehearsal (by hand). NHL and NCAABB have no scheduled bet-sheet task yet; they use these times when added.
param([string]$Rollback, [string]$Repo = 'C:\Github\Sports-Betting')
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

function Daily([string]$at, [string]$end) {
    $t = New-ScheduledTaskTrigger -Daily -At $at
    if ($end) { $t.EndBoundary = $end }
    $t
}
$plan = [ordered]@{
    'Gambling NBA morning'    = @((Daily '7:00 AM' $null))
    'Gambling NBA intraday'   = @((Daily '4:30 PM' $null))
    'Gambling NFL'            = @((Daily '7:00 AM' '2027-01-11T23:59:00'), (Daily '4:30 PM' '2027-01-11T23:59:00'))
    'Gambling NCAAFB morning' = @((Daily '7:00 AM' '2027-01-27T23:59:59'), (Daily '4:30 PM' '2027-01-27T23:59:59'))
}

# Check first; change nothing if a task is running.
$found = [ordered]@{}
foreach ($name in $plan.Keys) {
    $t = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if (-not $t) { Write-Host "Not registered, skipped: $name"; continue }
    if ($t.State -eq 'Running') { throw "$name is running; try again when it finishes. Nothing was changed." }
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
    Set-ScheduledTask -TaskName $name -Trigger $plan[$name] | Out-Null
    $info = Get-ScheduledTaskInfo -TaskName $name
    $times = ((Get-ScheduledTask -TaskName $name).Triggers | ForEach-Object { ([datetime]$_.StartBoundary).ToString('h:mm tt') }) -join ', '
    Write-Host ("{0}: {1}; next run {2}" -f $name, $times, $info.NextRunTime)
}
Write-Host "Rollback: powershell -ExecutionPolicy Bypass -File $PSCommandPath -Rollback $backup"
