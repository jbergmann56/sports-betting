# Apply the 2026-12-22 bet-sheet update on the PC: _current copies for Tableau and the regular-season timetable
# (scripts\betsheet_schedule.json: NFL and NCAAFB 7:30 AM; NBA 7:00 AM and 4:30 PM).
# Run in Windows PowerShell as yourself, not as Administrator:
#   powershell -ExecutionPolicy Bypass -File apply_betsheet_update.ps1 -Commit <reviewed main sha>
# Steps (each saves task definitions first, checks before changing anything, and prints its rollback command):
#   1. deploy_runtime_main.ps1 (taken from -Commit itself): NBA morning, intraday, closing observations and the NHL
#      overnight rehearsal run from a locked worktree at -Commit; NFL from its own worktree at the same commit.
#   2. install_ncaafb_refresh.ps1 from that worktree: the NCAAFB morning task runs an immutable copy of -Commit.
#   3. set_betsheet_schedule.ps1: triggers from scripts\betsheet_schedule.json; tasks out of season are disabled.
# Nothing here scores, places a wager or changes a model, release or the database.
param([Parameter(Mandatory=$true)][string]$Commit, [string]$Repo = 'C:\Github\Sports-Betting',
      [string]$Name = 'runtime-main-20261223', [string]$NflName = 'nfl-v5-runtime-20261223')
$ErrorActionPreference = 'Stop'
if ($Commit -notmatch '^[0-9a-f]{40}$') { throw 'pass the full 40-character commit' }
git -C $Repo fetch origin
if ($LASTEXITCODE -ne 0) { throw 'git fetch failed' }
git -C $Repo merge-base --is-ancestor $Commit origin/main
if ($LASTEXITCODE -ne 0) { throw "$Commit is not on origin/main" }

$work = Join-Path $env:TEMP "betsheet-update-$($Commit.Substring(0,12))"
New-Item -ItemType Directory -Force -Path $work | Out-Null
$deploy = Join-Path $work 'deploy_runtime_main.ps1'
git -C $Repo show "${Commit}:scripts/deploy_runtime_main.ps1" | Set-Content -Encoding UTF8 $deploy
if ($LASTEXITCODE -ne 0) { throw 'could not read deploy_runtime_main.ps1 from the commit' }

Write-Host '== 1. Runtime deploy (NBA, NHL overnight, NFL)'
& powershell -NoProfile -ExecutionPolicy Bypass -File $deploy -Commit $Commit -Repo $Repo -Name $Name -NflName $NflName
if ($LASTEXITCODE -ne 0) { throw 'runtime deploy stopped; see its message (it restores tasks itself)' }
$wt = Join-Path 'C:\Github\.worktrees\Sports-Betting' $Name

Write-Host '== 2. NCAAFB runtime'
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $wt 'scripts\install_ncaafb_refresh.ps1') -Repository $Repo
if ($LASTEXITCODE -ne 0) { throw 'NCAAFB install stopped; step 1 is in place, the NCAAFB task is unchanged' }

Write-Host '== 3. Schedule'
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $wt 'scripts\set_betsheet_schedule.ps1') -Repo $Repo
if ($LASTEXITCODE -ne 0) { throw 'schedule step stopped; steps 1-2 are in place, triggers unchanged' }
Write-Host "Done. Runtime $wt at $Commit; timetable from betsheet_schedule.json; _current files in $Repo\data\daily\<SPORT>\"
