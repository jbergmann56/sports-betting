# Retire runtime worktrees that no scheduled task uses (2026-12-28: several redeploys a day left full checkouts behind
# while the disk was full). Run in Windows PowerShell as yourself.
#   List only:  powershell -ExecutionPolicy Bypass -File retire_runtime_worktrees.ps1
#   Retire:     powershell -ExecutionPolicy Bypass -File retire_runtime_worktrees.ps1 -Apply
# Rules:
#   * only worktrees under C:\Github\.worktrees\Sports-Betting whose name starts with "runtime-";
#   * never one that any scheduled task names in its program, arguments or working folder, or that has local changes or
#     files besides its data/.venv links and bytecode caches (engineering policy: temporary worktrees);
#   * the newest -Keep unused ones (default 1) stay, so the latest saved task XML can still roll back to them;
#   * the data and .venv links are removed first (junctions only, never their targets), then git removes the worktree.
#     Its commit stays in Git history; the main checkout, data folder and environment are not touched.
#   * with -Apply it lists what it will remove and asks for "yes" before removing anything.
param([switch]$Apply, [int]$Keep = 1, [string]$Repo = 'C:\Github\Sports-Betting')
$ErrorActionPreference = 'Stop'
$root = 'C:\Github\.worktrees\Sports-Betting'

$actions = foreach ($t in Get-ScheduledTask) {
    foreach ($a in $t.Actions) { "$($a.Execute) $($a.Arguments) $($a.WorkingDirectory)" }
}
$used = @{}
$candidates = @()
foreach ($line in (git -C $Repo worktree list --porcelain | Select-String '^worktree ')) {
    $path = ($line.ToString() -replace '^worktree ', '') -replace '/', '\'
    if (-not $path.StartsWith($root + '\', 'OrdinalIgnoreCase')) { continue }
    $name = Split-Path $path -Leaf
    if (-not $name.StartsWith('runtime-')) { continue }
    $inUse = @($actions | Where-Object { $_ -like "*$path*" }).Count -gt 0
    if ($inUse) { $used[$name] = $true; Write-Host "IN USE  $name"; continue }
    $item = Get-Item $path -ErrorAction SilentlyContinue
    $candidates += [pscustomobject]@{ Name = $name; Path = $path; Exists = [bool]$item;
                                      Created = if ($item) { $item.CreationTime } else { [datetime]::MinValue } }
}
if ($used.Count -eq 0) { throw 'no scheduled task uses any runtime worktree; stopping (nothing retired)' }
$ordered = @($candidates | Sort-Object Created -Descending)
$keep = @($ordered | Select-Object -First $Keep)
$retire = @($ordered | Select-Object -Skip $Keep)
foreach ($k in $keep) { Write-Host "KEEP    $($k.Name) (newest unused, rollback target)" }
foreach ($r in $retire) { Write-Host "RETIRE  $($r.Name)$(if (-not $r.Exists) { ' (folder already gone; registration only)' })" }
if (-not $Apply) { Write-Host 'List only. Run again with -Apply to retire the RETIRE entries.'; exit 0 }
if ($retire.Count -eq 0) { Write-Host 'Nothing to retire.'; exit 0 }
if ((Read-Host "Type yes to remove the $($retire.Count) RETIRE worktree(s)") -ne 'yes') { Write-Host 'Nothing removed.'; exit 0 }

foreach ($r in $retire) {
    # Re-check right before removing: a deploy may have started using it.
    $now = $(foreach ($t in Get-ScheduledTask) { foreach ($a in $t.Actions) { "$($a.Execute) $($a.Arguments) $($a.WorkingDirectory)" } })
    if (@($now | Where-Object { $_ -like "*$($r.Path)*" }).Count -gt 0) { Write-Host "SKIPPED $($r.Name): now in use"; continue }
    if ($r.Exists) {
        # Engineering policy (temporary worktrees): idle, clean and free of unique local data before removal.
        $prev = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
        $local = @(git -C $r.Path status --porcelain --ignored 2>&1 | ForEach-Object { "$_" } |
                   Where-Object { $_ -notmatch '__pycache__/?$' -and $_ -notmatch '^(!!|\?\?) (data|\.venv)/?$' })
        $ErrorActionPreference = $prev
        if ($local.Count -gt 0) { Write-Host "SKIPPED $($r.Name): local changes or files: $($local -join '; ')"; continue }
        foreach ($j in 'data', '.venv') {
            $p = Join-Path $r.Path $j
            $i = Get-Item $p -Force -ErrorAction SilentlyContinue
            if ($i -and $i.LinkType -eq 'Junction') { cmd /c rmdir "$p" | Out-Null }
            elseif ($i) { Write-Host "SKIPPED $($r.Name): $j is not a junction"; continue 2 }
        }
    }
    $prev = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    git -C $Repo worktree unlock $r.Path 2>&1 | Out-Null
    $out = git -C $Repo worktree remove --force $r.Path 2>&1
    if ($LASTEXITCODE -ne 0) { git -C $Repo worktree prune 2>&1 | Out-Null }
    $ErrorActionPreference = $prev
    Write-Host ("REMOVED {0}: exists after = {1}" -f $r.Name, (Test-Path $r.Path))
}
if (-not (Test-Path (Join-Path $Repo 'data\gambling.sqlite'))) { throw 'main data folder check failed' }
Write-Host 'Main checkout data and .venv untouched.'
git -C $Repo worktree list | Select-String 'runtime'
