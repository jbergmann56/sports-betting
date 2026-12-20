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
& $python -B -s -m gambling ncaafb-refresh --include-phases *>> $log
exit $LASTEXITCODE
