# Recover the two external inputs of the NCAABB_V4_20261101 golden replay into a private, git-ignored folder.
# Usage (from the repository root):
#   powershell -ExecutionPolicy Bypass -File scripts\recover_ncaabb_golden_inputs.ps1
#   $env:GOLDEN_EXTERNAL_DIR = "$PWD\data\archives\golden_external"
#   python tests\golden\replay.py --fixture NCAABB_V4_20261101 --require-execution
# Both files are verified against the SHA-256 recorded in tests/golden/fixtures/NCAABB_V4_20261101/MANIFEST.json and
# removed again if they do not match. Neither file is committed (size; the master holds user-observation flags).
param(
    [string]$Archive = "G:\My Drive\Analytics\Gambling\backup_files\SAP_v06_Gambling_COMPLETE_2026-11-26.zip",
    [string]$Out = (Join-Path (Get-Location) "data\archives\golden_external")
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression.FileSystem

function Check($path, $want) {
    $got = (Get-FileHash -Algorithm SHA256 $path).Hash.ToLower()
    if ($got -ne $want) { Remove-Item $path; throw "$path sha256 $got does not match $want (removed)" }
    Write-Host "OK  $path"
}

# 1. NCAABB_DB_CLEAN_REBUILT_2021_2025.csv from the archived v0.6 conversation export (Drive backup_files;
#    identical copies also in the v0.6 conversation export and sports-analytics-platform-v0.8.10.zip)
$master = Join-Path $Out "NCAABB\basketball_audit\v4\NCAABB_DB_CLEAN_REBUILT_2021_2025.csv"
New-Item -ItemType Directory -Force (Split-Path $master) | Out-Null
$zip = [System.IO.Compression.ZipFile]::OpenRead($Archive)
try {
    $entry = $zip.Entries | Where-Object { $_.FullName -like "*originals/recovered_archives/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv" } | Select-Object -First 1
    if (-not $entry) { throw "member not found in $Archive" }
    [System.IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $master, $true)
} finally { $zip.Dispose() }
Check $master "9d2e77c0ebf2815c3a2b073f1959e1d5372b043e47c36c0b5793d111100bf179"

# 2. mbb_schedule_2026.csv: public SportsDataverse release asset (2025-26 season, unchanged since the Nov 1 run)
$sched = Join-Path $Out "NCAABB\nov01_v4_inputs\mbb_schedule_2026.csv"
New-Item -ItemType Directory -Force (Split-Path $sched) | Out-Null
Invoke-WebRequest -UseBasicParsing -OutFile $sched `
  "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_schedules/mbb_schedule_2026.csv"
Check $sched "4d3a8671fe8cfd2c4d4c2faaff4d70460afc4b55880e89d3d9bb8a4797639ac6"

Write-Host "Set GOLDEN_EXTERNAL_DIR=$Out to replay NCAABB_V4_20261101."
