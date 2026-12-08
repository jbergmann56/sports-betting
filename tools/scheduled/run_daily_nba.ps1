<#
.SYNOPSIS
  Scheduled NBA daily run: record recent ESPN finals, capture Bovada's NBA board, score today's slate.

.DESCRIPTION
  Meant for Windows Task Scheduler (docs/sports/nba.md, "Scheduled daily run"). Runs from a dedicated clean
  checkout (the runner), fast-forwarded to origin/main before each run, against the data folder given by
  -DataDir. Steps:
    1. git fetch + fast-forward to origin/main (skipped with -NoUpdate; a failed fast-forward is logged and
       the run continues on the current commit)
    2. python -m gambling results fetch --sport NBA  (the last -ResultsDays days through yesterday, Central)
    3. python -m gambling daily NBA --date <today, Central> --fetch
  Everything is appended to <DataDir>\logs\scheduled\nba_daily_<slate>_<UTC time>.log. The script reads public
  odds and results only and writes capture files, a run folder and database records. It never places wagers.
  Exit code: that of step 3 (0 also on a NO GAMES day; 2 when the Bovada fetch was incomplete).
#>
param(
    [string]$DataDir = $env:GAMBLING_DATA_DIR,
    [string]$Python = 'python',
    [int]$ResultsDays = 7,
    [switch]$NoUpdate
)
$ErrorActionPreference = 'Stop'
if (-not $DataDir) { throw 'Pass -DataDir or set GAMBLING_DATA_DIR to the folder that holds gambling.sqlite' }
$Repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$env:GAMBLING_DATA_DIR = $DataDir
$env:PYTHONIOENCODING = 'utf-8'

$central = [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTime]::UtcNow, 'Central Standard Time')
$slate = $central.ToString('yyyy-MM-dd')
$resultsFrom = $central.AddDays(-$ResultsDays).ToString('yyyy-MM-dd')
$resultsThrough = $central.AddDays(-1).ToString('yyyy-MM-dd')
$logDir = Join-Path $DataDir 'logs\scheduled'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir ('nba_daily_{0}_{1}.log' -f $slate, [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))

function Write-Log([string]$Text) { Add-Content -Path $log -Value $Text -Encoding UTF8 }

# Start-Process joins -ArgumentList with spaces and does not quote: no argument may contain a space.
function Invoke-Step([string]$Name, [string]$Exe, [string[]]$Arguments) {
    Write-Log ("`r`n=== {0} ({1:u})`r`n> {2} {3}" -f $Name, [DateTime]::UtcNow, $Exe, ($Arguments -join ' '))
    $out = [IO.Path]::GetTempFileName()
    $err = [IO.Path]::GetTempFileName()
    try {
        $p = Start-Process -FilePath $Exe -ArgumentList $Arguments -WorkingDirectory $Repo -NoNewWindow -Wait `
            -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
        foreach ($f in $out, $err) {
            $text = Get-Content -Path $f -Raw -Encoding UTF8
            if ($text) { Write-Log $text.TrimEnd() }
        }
        Write-Log ('exit {0}' -f $p.ExitCode)
        return $p.ExitCode
    } finally {
        Remove-Item -Path $out, $err -ErrorAction SilentlyContinue
    }
}

Write-Log ('NBA scheduled daily run: slate {0} (Central), runner {1}, data {2}' -f $slate, $Repo, $DataDir)
if (-not $NoUpdate) {
    Invoke-Step 'update code' 'git' @('fetch', '--quiet', 'origin') | Out-Null
    if ((Invoke-Step 'fast-forward to origin/main' 'git' @('merge', '--ff-only', '--quiet', 'origin/main')) -ne 0) {
        Write-Log 'fast-forward failed; continuing on the current commit'
    }
}
Invoke-Step 'code commit' 'git' @('log', '-1', '--format=%H|%cI') | Out-Null
$results = Invoke-Step 'ESPN finals' $Python @('-m', 'gambling', 'results', 'fetch', '--sport', 'NBA',
    '--date', $resultsFrom, '--through', $resultsThrough)
if ($results -ne 0) { Write-Log 'results fetch failed; the scorer blocks on its own if history is too stale' }
$code = Invoke-Step 'fetch + score' $Python @('-m', 'gambling', 'daily', 'NBA', '--date', $slate, '--fetch')
Write-Log ('done, exit {0}' -f $code)
exit $code
