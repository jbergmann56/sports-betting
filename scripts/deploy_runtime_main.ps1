# Move the checkout-based scheduled tasks (NBA morning, intraday, closing observations; NHL overnight) and the NFL
# task onto one reviewed commit of main, so every job that opens data\gambling.sqlite knows the same migrations.
# Run in Windows PowerShell as yourself, not as Administrator.
#   Deploy:   powershell -ExecutionPolicy Bypass -File deploy_runtime_main.ps1 -Commit <sha>
#   Rollback: powershell -ExecutionPolicy Bypass -File deploy_runtime_main.ps1 -Rollback <backup folder>
# What it does:
#   1. Checks every step first and changes nothing if a check fails.
#   2. Saves each task definition (XML) under data\backups\runtime-<stamp>\.
#   3. Creates a locked, detached worktree at -Commit without the tracked data\ folder, and links data and .venv to
#      the main checkout (same database, logs and environment). The main checkout and its uncommitted files are
#      left exactly as they are.
#   4. Runs smoke tests, then points the four tasks at the worktree (triggers and settings unchanged).
#   5. Deploys NFL from the same commit with deploy_nfl_runtime.ps1. If that fails, step 4 is undone.
# Scoring, models, releases and data are not changed. Migrations apply on the next scheduled run.
param(
    [string]$Commit,
    [string]$Rollback,
    [string]$Repo = 'C:\Github\Sports-Betting',
    [string]$Name = 'runtime-main-20261222',
    [string]$NflName = 'nfl-v5-runtime-20261222'
)
$ErrorActionPreference = 'Stop'
$Tasks = @('Gambling NBA morning', 'Gambling NBA intraday', 'Gambling NBA closing observations',
           'Gambling NHL overnight rehearsal')

function Restore-Tasks([string]$dir) {
    foreach ($xml in Get-ChildItem $dir -Filter 'task-*.xml') {
        $name = (Select-Xml -Path $xml.FullName -XPath '//*[local-name()="URI"]').Node.InnerText.TrimStart('\')
        Register-ScheduledTask -TaskName $name -Xml (Get-Content $xml.FullName -Raw) -Force | Out-Null
        Write-Host "Restored $name"
    }
}

if ($Rollback) {
    if (-not (Test-Path $Rollback)) { throw "backup folder not found: $Rollback" }
    Restore-Tasks $Rollback    # includes Gambling NFL, saved before any change
    exit 0
}
if (-not $Commit -or $Commit -notmatch '^[0-9a-f]{7,40}$') { throw 'pass -Commit <reviewed sha>' }

# ---- 1. Checks (no changes) ----
$root = 'C:\Github\.worktrees\Sports-Betting'
$new = Join-Path $root $Name
if (Test-Path $new) { throw "already exists: $new" }
if (Test-Path (Join-Path $root $NflName)) { throw "already exists: $(Join-Path $root $NflName)" }
$repoData = Join-Path $Repo 'data'
$repoVenv = Join-Path $Repo '.venv'
foreach ($p in $repoData, (Join-Path $repoVenv 'Scripts\python.exe')) { if (-not (Test-Path $p)) { throw "missing $p" } }
if ((Get-Item $repoData -Force).LinkType) { throw "$repoData is a link; expected the real data folder" }
git -C $Repo fetch origin
if ($LASTEXITCODE -ne 0) { throw 'git fetch failed' }
git -C $Repo merge-base --is-ancestor $Commit origin/main
if ($LASTEXITCODE -ne 0) { throw "$Commit is not on origin/main" }
$migrations = git -C $Repo ls-tree --name-only "${Commit}:gambling/db/migrations"
if (-not ($migrations -match '^0016_')) { throw "$Commit does not contain migration 0016" }

$escaped = [regex]::Escape($Repo + '\')
$found = @{}
foreach ($t in Get-ScheduledTask) {
    foreach ($a in $t.Actions) {
        $text = "$($a.Execute) $($a.Arguments) $($a.WorkingDirectory)"
        if ($text -match 'Sports-Betting') { Write-Host ("Task '{0}': {1}" -f $t.TaskName, $text.Trim()) }
    }
}
foreach ($name in $Tasks) {
    $t = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if (-not $t) { Write-Host "Not registered, skipped: $name"; continue }
    foreach ($a in $t.Actions) {
        $text = "$($a.Execute) $($a.Arguments) $($a.WorkingDirectory)"
        if ($text -notmatch $escaped) { throw "Task '$name' does not run from $Repo ($text); stopping" }
        foreach ($m in [regex]::Matches($text, $escaped + '[^"\s]+\.(bat|ps1|py)')) {
            $rel = $m.Value.Substring($Repo.Length + 1).Replace('\', '/')
            git -C $Repo cat-file -e "${Commit}:$rel" 2>$null
            if ($LASTEXITCODE -ne 0) { throw "Task '$name' uses $rel, which is not in $Commit; stopping" }
        }
    }
    $found[$name] = $t
}
if ($found.Count -eq 0) { throw 'none of the expected tasks are registered; stopping' }
$nflTask = Get-ScheduledTask -TaskName 'Gambling NFL'
$oldNfl = Split-Path -Parent (Split-Path -Parent $nflTask.Actions[0].Execute)
Write-Host "Current NFL runtime: $oldNfl"

# ---- 2. Backups ----
$stamp = Get-Date -Format 'yyyyMMddTHHmmss'
$backup = Join-Path $repoData "backups\runtime-$stamp"
New-Item -ItemType Directory -Path $backup | Out-Null
$i = 0
foreach ($name in @(@($found.Keys) + 'Gambling NFL')) {
    $i++
    Export-ScheduledTask -TaskName $name | Set-Content -Encoding Unicode (Join-Path $backup "task-$i.xml")
}
Set-Content -Path (Join-Path $backup 'nfl-old-runtime.txt') -Value $oldNfl
Write-Host "Saved task definitions: $backup"

# ---- 3. Worktree without data\, linked to the main checkout ----
git -C $Repo worktree add --no-checkout --detach $new $Commit
if ($LASTEXITCODE -ne 0) { throw 'worktree add failed' }
git -C $new sparse-checkout set --no-cone '/*' '!/data/'
git -C $new checkout --detach $Commit
if ($LASTEXITCODE -ne 0) { throw 'checkout failed' }
git -C $Repo worktree lock $new --reason 'Scheduled runtime (NBA, NHL overnight)'
$head = (git -C $new rev-parse HEAD).Trim()
if (-not $head.StartsWith($Commit)) { throw "worktree is at $head, not $Commit" }
if (Test-Path (Join-Path $new 'data')) { throw 'data folder was checked out; expected it to be excluded' }
New-Item -ItemType Junction -Path (Join-Path $new 'data') -Target $repoData | Out-Null
New-Item -ItemType Junction -Path (Join-Path $new '.venv') -Target $repoVenv | Out-Null
Write-Host "Linked data and .venv to $Repo"

# ---- 4. Smoke tests, then re-point ----
$python = Join-Path $new '.venv\Scripts\python.exe'
Push-Location $new
try {
    & $python -B -m unittest tests.test_nba_cash_windows tests.test_nba_clv tests.test_sheet_links tests.test_capture_status tests.test_bovada tests.test_nfl_v5_sheet
    if ($LASTEXITCODE -ne 0) { throw 'smoke tests failed; no task was changed' }
} finally { Pop-Location }

foreach ($name in @($found.Keys)) {
    $waited = 0
    while ((Get-ScheduledTask -TaskName $name).State -eq 'Running' -and $waited -lt 60) { Start-Sleep 5; $waited++ }
    if ((Get-ScheduledTask -TaskName $name).State -eq 'Running') { Restore-Tasks $backup; throw "$name is still running; restored all tasks" }
    $t = Get-ScheduledTask -TaskName $name
    foreach ($a in $t.Actions) {
        $a.Execute = $a.Execute -replace $escaped, ($new + '\')
        if ($a.Arguments) { $a.Arguments = $a.Arguments -replace $escaped, ($new + '\') }
        if ($a.WorkingDirectory) {
            $a.WorkingDirectory = if ($a.WorkingDirectory -eq $Repo) { $new } else { $a.WorkingDirectory -replace $escaped, ($new + '\') }
        }
    }
    Set-ScheduledTask -TaskName $name -Action $t.Actions | Out-Null
    (Get-ScheduledTask -TaskName $name).Actions | ForEach-Object { Write-Host ("{0}: {1} {2} [{3}]" -f $name, $_.Execute, $_.Arguments, $_.WorkingDirectory) }
}

# ---- 5. NFL from the same commit ----
$nflScript = Join-Path $new 'scripts\deploy_nfl_runtime.ps1'
& powershell -ExecutionPolicy Bypass -File $nflScript -Commit $Commit -Name $NflName -Repo $Repo -Old $oldNfl
if ($LASTEXITCODE -ne 0) {
    Restore-Tasks $backup
    throw 'NFL deploy failed; the NBA and NHL tasks were restored to their previous runtime'
}
Write-Host "Deployed $Commit. Runtime: $new. NFL: $(Join-Path $root $NflName)."
Write-Host "Rollback: powershell -ExecutionPolicy Bypass -File $PSCommandPath -Rollback $backup"
