# Run from a reviewed checkout as the signed-in Windows user.
[CmdletBinding()]
param([string]$Python = 'C:\ProgramData\anaconda3\pythonw.exe')

$ErrorActionPreference = 'Stop'
$name = 'Sports-Betting worktree cleanup'
$description = 'Verify and archive idle merged Sports-Betting worktrees. Keep branch refs.'
$source = Join-Path $PSScriptRoot 'worktree_cleanup.py'
$homeDir = Join-Path $env:LOCALAPPDATA 'Sports-Betting\maintenance'
$repo = 'C:\Github\Sports-Betting'
if (!(Test-Path -LiteralPath $Python -PathType Leaf) -or
    !(Test-Path -LiteralPath "$repo\.git" -PathType Container)) { throw 'Check Python and repository paths' }
$existing = Get-ScheduledTask -TaskPath '\' | Where-Object TaskName -eq $name
if ($existing -and ($existing.Description -ne $description -or $existing.State -in 'Running','Disabled')) {
    throw 'Task has a different owner, is running or was disabled. Leaving it unchanged.'
}
$hash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$installed = Join-Path $homeDir "cleanup-$hash.py"
New-Item -ItemType Directory -Path $homeDir -Force | Out-Null
if (!(Test-Path -LiteralPath $installed)) {
    [IO.File]::Copy($source, $installed, $false)
}
if ((Get-FileHash -LiteralPath $installed).Hash -ne $hash) { throw 'Installed script hash mismatch' }
$action = New-ScheduledTaskAction -Execute $Python -WorkingDirectory $homeDir `
    -Argument ('-I -B -S "' + $installed + '" --apply')
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(15) -RepetitionInterval (New-TimeSpan -Minutes 15)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 12)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) `
    -RunLevel Limited -LogonType Interactive
$params = @{
    TaskName=$name; TaskPath='\'; Action=$action; Description=$description
    Trigger=$trigger; Settings=$settings; Principal=$principal; Force=[bool]$existing
}
Register-ScheduledTask @params | Out-Null
Get-ScheduledTaskInfo -TaskName $name | Select-Object TaskName,NextRunTime
