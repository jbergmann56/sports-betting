# Execute the private, commit-pinned installation without depending on the checked-out branch.
param([Parameter(Mandatory=$true)][string]$Repository)
$ErrorActionPreference = 'Stop'
$central = [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTime]::UtcNow, 'Central Standard Time')
if ($central.Date -gt [datetime]::new(2027,1,27)) { exit 0 }
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$env:GAMBLING_DATA_DIR = Join-Path $Repository 'data'
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = ''
$logDir = Join-Path $Repository 'data\logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir ('ncaafb-' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ') + '.log')
$python = Join-Path $Repository '.venv\Scripts\python.exe'
"Scheduled NCAAFB research refresh from $PWD" | Out-File -Encoding unicode -LiteralPath $log
# Morning routine (betsheet-standard): record recent finals first. A results error is logged and the run continues.
$first = $central.Date.AddDays(-3).ToString('yyyy-MM-dd')
$last = $central.Date.AddDays(-1).ToString('yyyy-MM-dd')
"[morning] NCAAFB results fetch $first through $last" | Out-File -Append -Encoding unicode -LiteralPath $log
# cmd.exe does the redirect: Windows PowerShell 5.1 turns any native stderr line (such as the disk-space warning)
# into a terminating error under ErrorActionPreference=Stop, which ended the 2026-12-29 run right here.
cmd.exe /d /c "`"$python`" -B -s -m gambling results fetch --sport NCAAFB --date $first --through $last >> `"$log`" 2>&1"
if ($LASTEXITCODE -ne 0) { "[morning] NCAAFB results fetch exited $LASTEXITCODE; continuing" | Out-File -Append -Encoding unicode -LiteralPath $log }
# Capture and score. ncaafb-refresh stops with a blocked record when the Bovada capture fails: no sheet from an old board.
# cmd.exe does the redirect so PowerShell never turns stderr text into a terminating error; the exit code is logged.
cmd.exe /d /c "`"$python`" -B -s -m gambling ncaafb-refresh --include-phases >> `"$log`" 2>&1"
$code = $LASTEXITCODE
"[morning] NCAAFB refresh exited $code" | Out-File -Append -Encoding unicode -LiteralPath $log
if ($code -eq 0) {
    # Load the new capture into the line-history tables. An ingest error is logged, never fatal.
    cmd.exe /d /c "`"$python`" -B -s -m gambling ingest --all >> `"$log`" 2>&1"
    if ($LASTEXITCODE -ne 0) { "[morning] NCAAFB ingest exited $LASTEXITCODE (not fatal)" | Out-File -Append -Encoding unicode -LiteralPath $log }
}
exit $code
