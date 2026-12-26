# One entry point for Codex and Claude. Resolve the deployed engine on every invocation.
[CmdletBinding(DefaultParameterSetName='Read')]
param(
    [Parameter(ParameterSetName='Read')][ValidatePattern('^\d{8}T\d{6}Z$')][string]$RunId,
    [Parameter(Mandatory,ParameterSetName='Board')][string]$Board,
    [Parameter(Mandatory,ParameterSetName='Capture')][string]$Capture,
    [Parameter(ParameterSetName='Read')][string]$CompareBoard,
    [ValidatePattern('^\d{4}-\d{2}-\d{2}$')][string]$Date,
    [string]$AsOf
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$tasks = @(Get-ScheduledTask -TaskName 'Gambling NBA*')
$roots = foreach ($name in 'Gambling NBA morning','Gambling NBA intraday','Gambling NBA closing observations') {
    $task = @($tasks | Where-Object TaskName -eq $name)
    if ($task.Count -ne 1) { throw "Missing or ambiguous NBA task $name" }
    $actions = @($task[0].Actions)
    if ($actions.Count -ne 1) { throw "Ambiguous task action for $name" }
    $a = $actions[0]
    $program = (Get-Item -LiteralPath $a.Execute).FullName
    $root = Split-Path -Parent (Split-Path -Parent $program)
    if ($name -eq 'Gambling NBA closing observations') { $root = Split-Path -Parent $root }
    if ($a.WorkingDirectory -and $a.WorkingDirectory.TrimEnd('\') -ne $root) { throw "Working folder mismatch for $name" }
    $root
}
$unique = @($roots | Sort-Object -Unique)
if ($unique.Count -ne 1) { throw "NBA task runtimes differ. Reconcile the deployment before scoring." }
$runtime = $unique[0]
$python = Join-Path $runtime '.venv\Scripts\python.exe'
$params = @('-I','-B','-X','utf8',(Join-Path $PSScriptRoot 'nba_shared.py'),$repo)
if ($RunId) { $params += @('--run-id',$RunId) }
if ($Date) { $params += @('--date',$Date) }
if ($AsOf) { $params += @('--as-of',$AsOf) }
if ($Board) { $params += @('--board',(Get-Item -LiteralPath $Board).FullName) }
if ($Capture) { $params += @('--capture',(Get-Item -LiteralPath $Capture).FullName) }
if ($CompareBoard) { $params += @('--compare',(Get-Item -LiteralPath $CompareBoard).FullName) }
Push-Location -LiteralPath $runtime
try {
    & $python @params
    if ($LASTEXITCODE -ne 0) { throw "NBA delivery failed in $runtime. No fallback used." }
} finally { Pop-Location }
