# Install a new, immutable runtime from the current commit. Keep all earlier deployments.
param([string]$Repository)
$ErrorActionPreference = 'Stop'
$sourceRoot = Split-Path -Parent $PSScriptRoot
if (!$Repository) { $Repository = $sourceRoot }
$root = (Resolve-Path -LiteralPath $Repository).Path
if ((Get-TimeZone).Id -ne 'Central Standard Time') { throw 'Expected Central time on this host' }
$commit = (git -C $sourceRoot rev-parse HEAD).Trim()
if ($commit -notmatch '^[0-9a-f]{40}$') { throw 'Invalid Git revision' }
$runtime = Join-Path $root ".local_archive\ncaafb-scheduled\$commit"
$model = '.local_archive\NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip'
$source = Join-Path $root $model
if ((Get-FileHash -LiteralPath $source).Hash -ne '01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247') {
    throw 'Incorrect R13 archive'
}
if (!(Test-Path -LiteralPath (Join-Path $root '.venv\Scripts\python.exe'))) { throw 'Missing environment' }
if (Test-Path -LiteralPath $runtime) { throw "Already deployed $commit" }
New-Item -ItemType Directory -Path "$runtime\.local_archive" -Force | Out-Null
$files = @(
    'gambling', 'scripts/morning_ncaafb.ps1', 'docs/betsheets/all-sports-inline.html',
    'scripts/research/ncaafb_p6.py', 'scripts/research/ncaafb_p6_inputs.json',
    'scripts/research/ncaafb_p6_check.py', 'scripts/research/ncaafb_p6_report.py',
    'scripts/research/ncaafb_p7.py', 'scripts/research/ncaafb_p7_prices.py'
)
git -C $sourceRoot archive --format=zip "--output=$runtime\app.zip" $commit -- @files
if ($LASTEXITCODE -ne 0) { throw 'Archive creation failed' }
Expand-Archive -LiteralPath "$runtime\app.zip" -DestinationPath $runtime
Copy-Item -LiteralPath $source -Destination (Join-Path $runtime $model)
$runner = Join-Path $runtime 'scripts\morning_ncaafb.ps1'
if (!(Test-Path -LiteralPath $runner)) { throw 'Missing runner' }
Push-Location -LiteralPath $runtime
try {
    $check = 'import sys; from pathlib import Path; from gambling.betsheets.ncaafb.morning_view import TEMPLATE; from gambling.betsheets.ncaafb.morning_phases import parameters, challenger; TEMPLATE.read_bytes(); root=Path(sys.argv[1]); parameters(root); challenger.study(root)'
    & (Join-Path $root '.venv\Scripts\python.exe') -B -s -c $check (Join-Path $root 'data\daily\NCAAFB')
    if ($LASTEXITCODE -ne 0) { throw 'Daily model verification failed' }
} finally { Pop-Location }
$task = 'Gambling NCAAFB morning'
$prior = Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
if ($prior -and $prior.Description -notlike 'Read-only NCAAFB research through January 27, 2027.*') {
    throw 'Task name belongs to an unrelated job'
}
$action = New-ScheduledTaskAction -Execute (Get-Command powershell.exe).Source -WorkingDirectory $runtime -Argument (
    '-NoProfile -NonInteractive -WindowStyle Hidden -ExecutionPolicy RemoteSigned -File "' + $runner + '" -Repository "' + $root + '"')
if ($prior) {
    if ($prior.State -eq 'Running') { throw 'Morning refresh is already running' }
    Export-ScheduledTask -TaskName $task | Out-File -Encoding unicode -LiteralPath "$runtime\previous-task.xml"
    $prior.Actions = @($action)
    $prior.Description = "Read-only NCAAFB research through January 27, 2027. $commit"
    Set-ScheduledTask -InputObject $prior
    return
}
# Owner setting 2026-12-22 (scripts\betsheet_schedule.json): 7:30 AM Central, regular season and postseason through the 2027-01-25 CFP final (regular season ended 2026-12-12;
# set_betsheet_schedule.ps1 disables the task outside the season).
$trigger = New-ScheduledTaskTrigger -Daily -At '07:30'
$trigger.EndBoundary = '2027-01-25T23:59:59'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $task -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Read-only NCAAFB research through January 27, 2027. $commit" -Force
