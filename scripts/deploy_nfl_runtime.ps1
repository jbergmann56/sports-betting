# Deploy (or roll back) the NFL scheduled runtime. Run in Windows PowerShell as yourself, not as Administrator.
#   Deploy:   powershell -ExecutionPolicy Bypass -File scripts\deploy_nfl_runtime.ps1 -Commit <sha>
#   Rollback: powershell -ExecutionPolicy Bypass -File scripts\deploy_nfl_runtime.ps1 -Rollback
# It creates a new locked, detached worktree at the reviewed commit, mirrors the links the current runtime uses
# (data, .venv), checks the pipeline version, saves the current task definition, then re-registers "Gambling NFL"
# from the new worktree (same settings, triggers from that worktree's register_nfl_task.ps1). Scoring, models and
# data are not touched. Rollback points the task back at the previous runtime worktree.
param(
    [string]$Commit,
    [string]$Name = 'nfl-v5-runtime-20261222',
    [string]$Repo = 'C:\Github\Sports-Betting',
    [string]$Old = 'C:\Github\.worktrees\Sports-Betting\nfl-v4-runtime-20261218',
    [switch]$Rollback
)
$ErrorActionPreference = 'Stop'
$root = 'C:\Github\.worktrees\Sports-Betting'
$new = Join-Path $root $Name
$stamp = Get-Date -Format 'yyyyMMddTHHmmss'
$backup = Join-Path $Repo "data\backups\nfl-task-before-$stamp.xml"
Export-ScheduledTask -TaskName 'Gambling NFL' | Set-Content -Encoding UTF8 $backup
Write-Host "Saved current task definition: $backup"

if ($Rollback) {
    & powershell -ExecutionPolicy Bypass -File (Join-Path $Old 'scripts\register_nfl_task.ps1')
    (Get-ScheduledTask 'Gambling NFL').Actions | Format-List Execute, Arguments
    Write-Host "Rolled back to $Old"
    exit 0
}
if (-not $Commit -or $Commit -notmatch '^[0-9a-f]{7,40}$') { throw 'pass -Commit <reviewed sha>' }
git -C $Repo fetch origin
if (Test-Path $new) { throw "already exists: $new" }
git -C $Repo worktree add --detach $new $Commit
git -C $Repo worktree lock $new --reason 'NFL scheduled runtime'
$head = (git -C $new rev-parse HEAD).Trim()
if (-not $head.StartsWith($Commit)) { throw "worktree is at $head, not $Commit" }
if (git -C $new status --porcelain) { throw 'new worktree is not clean' }

# Where the runtime writes data: GAMBLING_DATA_DIR (user or machine), else a data link in the old runtime.
$dataDir = [Environment]::GetEnvironmentVariable('GAMBLING_DATA_DIR', 'User')
if (-not $dataDir) { $dataDir = [Environment]::GetEnvironmentVariable('GAMBLING_DATA_DIR', 'Machine') }
$oldData = Get-Item (Join-Path $Old 'data') -Force -ErrorAction SilentlyContinue
if (-not $dataDir -and -not ($oldData -and $oldData.LinkType)) {
    throw 'cannot tell where the old runtime writes data (no GAMBLING_DATA_DIR and data is not a link); stopping'
}
Write-Host ("Data folder: " + ($(if ($dataDir) { "$dataDir (GAMBLING_DATA_DIR)" } else { "link " + $oldData.Target })))

# Mirror only links (and a .venv folder) from the old runtime; tracked folders such as data stay as checked out.
foreach ($item in '.venv', 'data') {
    $src = Join-Path $Old $item
    $dst = Join-Path $new $item
    if (-not (Test-Path $src)) { continue }
    $info = Get-Item $src -Force
    if (-not $info.LinkType -and $item -ne '.venv') { continue }
    $target = if ($info.LinkType) { $info.Target | Select-Object -First 1 } else { $info.FullName }
    if (Test-Path $dst) {
        if ((Get-Item $dst -Force).LinkType) { continue }
        if ((Get-ChildItem $dst -Force | Measure-Object).Count -gt 0) { Write-Host "Keeping checked-out $dst"; continue }
        Remove-Item $dst -Force
    }
    New-Item -ItemType Junction -Path $dst -Target $target | Out-Null
    Write-Host "Linked $dst -> $target"
}

$python = Join-Path $new '.venv\Scripts\python.exe'
Push-Location $new
try {
    $version = & $python -c "import gambling.pipeline.nfl as n; print(n.PIPELINE_ID)"
    if ($version -ne 'gambling.pipeline.nfl/5') { throw "unexpected pipeline: $version" }
    & $python -m unittest tests.test_nfl_v5_sheet tests.test_bovada tests.test_capture_status
    if ($LASTEXITCODE -ne 0) { throw 'smoke tests failed' }
} finally { Pop-Location }

& powershell -ExecutionPolicy Bypass -File (Join-Path $new 'scripts\register_nfl_task.ps1')
$task = Get-ScheduledTask 'Gambling NFL'
$task.Actions | Format-List Execute, Arguments
($task.Triggers | Measure-Object).Count | ForEach-Object { Write-Host "Triggers: $_" }
Write-Host "Deployed $Commit at $new. Rollback: scripts\deploy_nfl_runtime.ps1 -Rollback"
