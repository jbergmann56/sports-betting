# Move every scheduled task that opens data\gambling.sqlite (NBA morning, intraday, closing observations; NFL; NHL
# morning and overnight rehearsal when registered) onto ONE locked worktree at a reviewed commit of main, so all of
# them run the same code and know the same database and accounts migrations.
# Run in Windows PowerShell as yourself, not as Administrator.
#   Deploy:   powershell -ExecutionPolicy Bypass -File deploy_runtime_main.ps1 -Commit <sha>
#   Rollback: powershell -ExecutionPolicy Bypass -File deploy_runtime_main.ps1 -Rollback <backup folder>
# What it does:
#   1. Checks every step first and changes nothing if a check fails.
#   2. Saves each task definition (XML) under data\backups\runtime-<stamp>\.
#   3. Creates a locked, detached worktree at -Commit without the tracked data\ folder, and links data and .venv to
#      the main checkout (same database, logs and environment). The main checkout and its uncommitted files are
#      left exactly as they are.
#   4. Runs smoke tests (including the NFL pipeline version), then points each task at the worktree. Only the
#      program and working folder change; triggers, settings and the data folder (GAMBLING_DATA_DIR) are kept.
#      If any step fails after a task changed, every task is restored from the saved XML.
# Scoring, models, releases and data are not changed. Migrations apply on the next scheduled run.
# 2026-12-24: one runtime for NFL too (the NFL task keeps its cmd /c set GAMBLING_DATA_DIR action; only its working
# folder moves). Native commands run through Invoke-Native, so git/python progress text on stderr can no longer stop
# the script under Windows PowerShell 5.1 when output is redirected (the 12/23 run stopped silently that way).
param(
    [string]$Commit,
    [string]$Rollback,
    [string]$Repo = 'C:\Github\Sports-Betting',
    [string]$Name = 'runtime-main-20261224',
    [string]$NflName    # accepted for older callers; NFL now runs from the same worktree
)
$ErrorActionPreference = 'Stop'
$Tasks = @('Gambling NBA morning', 'Gambling NBA intraday', 'Gambling NBA closing observations', 'Gambling NBA Forecast Card', 'Gambling NFL',
           'Gambling NHL morning', 'Gambling NHL overnight rehearsal', 'Gambling NCAABB')
$WorktreeRoot = 'C:\Github\.worktrees\Sports-Betting'

function Invoke-Native {
    # Invoke-Native <program> <arguments...>: run a native program and return its output as text (stdout and
    # stderr). Never throws on stderr text; the exit code is left in $script:NativeExit.
    $exe = $args[0]
    $rest = @($args | Select-Object -Skip 1)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { $out = & $exe @rest 2>&1 | ForEach-Object { "$_" } } finally { $ErrorActionPreference = $prev }
    $script:NativeExit = $LASTEXITCODE
    return $out
}
function Invoke-Git {
    $out = Invoke-Native git.exe @args
    if ($script:NativeExit -ne 0) { throw "git $($args -join ' ') failed: $($out -join ' ')" }
    return $out
}

function Restore-Tasks([string]$dir) {
    foreach ($xml in Get-ChildItem $dir -Filter 'task-*.xml') {
        $name = (Select-Xml -Path $xml.FullName -XPath '//*[local-name()="URI"]').Node.InnerText.TrimStart('\')
        Register-ScheduledTask -TaskName $name -Xml (Get-Content $xml.FullName -Raw) -Force | Out-Null
        Write-Host "Restored $name"
    }
}

function Move-Path([string]$text, [string]$base, [string]$new) {
    # Replace the runtime folder $base with $new in a path or argument string. Paths into the main checkout's data
    # folder are kept, so the database, logs and captures stay where they are.
    if (-not $text) { return $text }
    $b = [regex]::Escape($base.TrimEnd('\'))
    return [regex]::Replace($text, $b + '(?=\\|"|\s|$)(?!\\data(\\|"|\s|$))', $new.Replace('$', '$$'),
                            [Text.RegularExpressions.RegexOptions]::IgnoreCase)
}

if ($Rollback) {
    if (-not (Test-Path $Rollback)) { throw "backup folder not found: $Rollback" }
    Restore-Tasks $Rollback
    exit 0
}
if (-not $Commit -or $Commit -notmatch '^[0-9a-f]{7,40}$') { throw 'pass -Commit <reviewed sha>' }
# Disk preflight (2026-12-28): the 12/22-12/28 full C: drive broke replays, a pin and archive copies. Refuse below
# 2 GB free (a deploy plus smoke tests needs room); warn below the 20 GB operating headroom target.
$drive = Get-PSDrive -Name ((Split-Path -Qualifier $Repo).TrimEnd(':'))
$freeGB = [math]::Round($drive.Free / 1GB, 2)
if ($freeGB -lt 2) { throw "only $freeGB GB free on $($drive.Name):; free space first (data\tools\disk_report.ps1 lists the largest folders)" }
if ($freeGB -lt 20) { Write-Warning "only $freeGB GB free on $($drive.Name): (target 20 GB); runs block below 0.5 GB" }

# ---- 1. Checks (no changes) ----
$new = Join-Path $WorktreeRoot $Name
if (Test-Path $new) { throw "already exists: $new" }
if ((Invoke-Git -C $Repo worktree list --porcelain) -match [regex]::Escape(($new -replace '\\', '/'))) {
    throw "a worktree named $Name is already registered; pass another -Name"
}
$repoData = Join-Path $Repo 'data'
$repoVenv = Join-Path $Repo '.venv'
foreach ($p in $repoData, (Join-Path $repoVenv 'Scripts\python.exe')) { if (-not (Test-Path $p)) { throw "missing $p" } }
if ((Get-Item $repoData -Force).LinkType) { throw "$repoData is a link; expected the real data folder" }
Invoke-Git -C $Repo fetch origin | Out-Null
Invoke-Native git.exe -C $Repo merge-base --is-ancestor $Commit origin/main | Out-Null
if ($script:NativeExit -ne 0) { throw "$Commit is not on origin/main" }
$migrations = Invoke-Git -C $Repo ls-tree --name-only "${Commit}:gambling/db/migrations"
if (-not ($migrations -match '^0016_')) { throw "$Commit does not contain database migration 0016" }

$found = [ordered]@{}
foreach ($t in Get-ScheduledTask) {
    foreach ($a in $t.Actions) {
        $text = "$($a.Execute) $($a.Arguments) [$($a.WorkingDirectory)]"
        if ($text -match 'Sports-Betting') { Write-Host ("Task '{0}': {1}" -f $t.TaskName, $text.Trim()) }
    }
}
foreach ($name in $Tasks) {
    $t = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if (-not $t) { Write-Host "Not registered, skipped: $name"; continue }
    # The task's current runtime folder: its working folder if that is a checkout; else the worktree its program
    # runs from (NBA morning has no working folder: after the 12/24 deploy it runs
    # <WorktreeRoot>\runtime-main-20261224\scripts\morning_nba.bat); else the main checkout.
    $wd = $t.Actions[0].WorkingDirectory
    $inWorktree = [regex]::Match("$($t.Actions[0].Execute)", '^' + [regex]::Escape($WorktreeRoot.TrimEnd('\') + '\') + '[^\\"]+', 'IgnoreCase')
    $base = if ($wd -and (Test-Path (Join-Path $wd '.git'))) { $wd.TrimEnd('\') } elseif ($inWorktree.Success -and (Test-Path (Join-Path $inWorktree.Value '.git'))) { $inWorktree.Value } else { $Repo }
    $all = ($t.Actions | ForEach-Object { "$($_.Execute) $($_.Arguments) $($_.WorkingDirectory)" }) -join ' '
    if ($all -notmatch [regex]::Escape($base)) { throw "Task '$name' does not run from $base ($all); stopping" }
    # Every script the task names (absolute under its runtime, or relative scripts\...) must exist in -Commit.
    $rels = @()
    foreach ($m in [regex]::Matches($all, [regex]::Escape($base + '\') + '([^"\s&]+\.(bat|ps1|py))')) { $rels += $m.Groups[1].Value }
    foreach ($m in [regex]::Matches($all, '(?<![\\\w])(scripts\\[^"\s&]+\.(bat|ps1|py))')) { $rels += $m.Groups[1].Value }
    foreach ($rel in $rels) {
        Invoke-Native git.exe -C $Repo cat-file -e ("${Commit}:" + $rel.Replace('\', '/')) | Out-Null
        if ($script:NativeExit -ne 0) { throw "Task '$name' uses $rel, which is not in $Commit; stopping" }
    }
    $found[$name] = $base
    Write-Host "Will move '$name' from $base"
}
if ($found.Count -eq 0) { throw 'none of the expected tasks are registered; stopping' }

# ---- 2. Backups ----
$stamp = Get-Date -Format 'yyyyMMddTHHmmss'
$backup = Join-Path $repoData "backups\runtime-$stamp"
New-Item -ItemType Directory -Path $backup | Out-Null
$i = 0
foreach ($name in @($found.Keys)) {
    $i++
    Export-ScheduledTask -TaskName $name | Set-Content -Encoding Unicode (Join-Path $backup "task-$i.xml")
}
Write-Host "Saved task definitions: $backup"

# ---- 3. Worktree without data\, linked to the main checkout ----
Invoke-Git -C $Repo worktree add --no-checkout --detach $new $Commit | Write-Host
Invoke-Git -C $new sparse-checkout set --no-cone '/*' '!/data/' | Write-Host
Invoke-Git -C $new checkout --detach $Commit | Write-Host
Invoke-Git -C $Repo worktree lock $new --reason 'Scheduled runtime (NBA, NFL, NHL)' | Write-Host
$head = ((Invoke-Git -C $new rev-parse HEAD) | Select-Object -Last 1).Trim()
if (-not $head.StartsWith($Commit)) { throw "worktree is at $head, not $Commit" }
if (Test-Path (Join-Path $new 'data')) { throw 'data folder was checked out; expected it to be excluded' }
New-Item -ItemType Junction -Path (Join-Path $new 'data') -Target $repoData | Out-Null
New-Item -ItemType Junction -Path (Join-Path $new '.venv') -Target $repoVenv | Out-Null
Write-Host "Linked data and .venv to $Repo"

# ---- 4. Smoke tests, then re-point (restore everything on any failure) ----
$python = Join-Path $new '.venv\Scripts\python.exe'
Push-Location $new
try {
    $version = (Invoke-Native $python -B -c 'import gambling.pipeline.nfl as n; print(n.PIPELINE_ID)') | Select-Object -Last 1
    if ($version -ne 'gambling.pipeline.nfl/5') { throw "unexpected NFL pipeline: $version" }
    $out = Invoke-Native $python -B -m unittest tests.test_nba_cash_windows tests.test_nba_clv tests.test_sheet_links tests.test_capture_status tests.test_bovada tests.test_nfl_v5_sheet tests.test_nfl_phase5
    $out | Select-Object -Last 4 | Write-Host
    if ($script:NativeExit -ne 0) { throw 'smoke tests failed; no task was changed' }
} finally { Pop-Location }

try {
    foreach ($name in @($found.Keys)) {
        $base = $found[$name]
        $waited = 0
        while ((Get-ScheduledTask -TaskName $name).State -eq 'Running' -and $waited -lt 60) { Start-Sleep 5; $waited++ }
        if ((Get-ScheduledTask -TaskName $name).State -eq 'Running') { throw "$name is still running after 5 minutes" }
        $t = Get-ScheduledTask -TaskName $name
        foreach ($a in $t.Actions) {
            $a.Execute = Move-Path $a.Execute $base $new
            $a.Arguments = Move-Path $a.Arguments $base $new
            $a.WorkingDirectory = Move-Path $a.WorkingDirectory $base $new
        }
        Set-ScheduledTask -TaskName $name -Action $t.Actions | Out-Null
        foreach ($a in (Get-ScheduledTask -TaskName $name).Actions) {
            Write-Host ("{0}: {1} {2} [{3}]" -f $name, $a.Execute, $a.Arguments, $a.WorkingDirectory)
            if ($a.Execute -notmatch 'cmd\.exe$' -and -not (Test-Path $a.Execute)) { throw "$name program not found: $($a.Execute)" }
        }
    }
} catch {
    Write-Host "Stopped: $($_.Exception.Message). Restoring every task."
    Restore-Tasks $backup
    throw
}
Write-Host "Deployed $Commit. Runtime for all moved tasks: $new"
Write-Host "Rollback: powershell -ExecutionPolicy Bypass -File $PSCommandPath -Rollback $backup"
