# Read-only disk usage report for C:. Deletes nothing. Writes one small text file under data\reports\disk\.
# Run in Windows PowerShell as yourself:  powershell -ExecutionPolicy Bypass -File C:\Github\Sports-Betting\scripts\disk_report.ps1
$ErrorActionPreference = 'SilentlyContinue'
function SizeGB($path) {
    if (-not (Test-Path -LiteralPath $path)) { return $null }
    $sum = (Get-ChildItem -LiteralPath $path -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
    return [math]::Round($sum / 1GB, 2)
}
$out = New-Object System.Collections.Generic.List[string]
$d = Get-PSDrive C
$out.Add(("C: free {0:N2} GB of {1:N2} GB  ({2})" -f ($d.Free/1GB), (($d.Used+$d.Free)/1GB), (Get-Date -Format o)))
$out.Add("")
$out.Add("== Known suspects (GB) ==")
$u = $env:USERPROFILE
$suspects = @(
  "$u\AppData\Local\Google\DriveFS", "$u\AppData\Local\Temp", "C:\Windows\Temp",
  "$u\AppData\Roaming\Claude", "$u\AppData\Local\Claude", "$u\AppData\Local\AnthropicClaude",
  "$u\AppData\Local\Packages", "$u\AppData\Local\Docker", "$u\AppData\Local\pip\Cache",
  "$u\AppData\Local\uv", "$u\.cache", "$u\Downloads", "$u\OneDrive",
  "C:\Github\.worktrees", "C:\Github\Sports-Betting\data", "C:\Github\Sports-Betting\.local_archive",
  "C:\`$Recycle.Bin", "C:\Windows\SoftwareDistribution\Download"
)
foreach ($s in $suspects) { $g = SizeGB $s; if ($g -ne $null) { $out.Add(("{0,9:N2}  {1}" -f $g, $s)) } }
foreach ($f in 'C:\pagefile.sys','C:\hiberfil.sys','C:\swapfile.sys') {
  $i = Get-Item -LiteralPath $f -Force; if ($i) { $out.Add(("{0,9:N2}  {1}" -f ($i.Length/1GB), $f)) } }
$out.Add("")
$out.Add("== Largest folders two levels under C:\ and under your profile (GB) ==")
$rows = @()
foreach ($root in @('C:\', $u, "$u\AppData\Local", "$u\AppData\Roaming")) {
  foreach ($c in (Get-ChildItem -LiteralPath $root -Directory -Force)) {
    if ($c.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
    $rows += [pscustomobject]@{ GB = (SizeGB $c.FullName); Path = $c.FullName }
  }
}
$rows | Sort-Object GB -Descending | Select-Object -First 25 | ForEach-Object { $out.Add(("{0,9:N2}  {1}" -f $_.GB, $_.Path)) }
$out.Add("")
$out.Add("== Files over 2 GB anywhere under your profile and C:\Github ==")
Get-ChildItem -LiteralPath $u, 'C:\Github' -Recurse -File -Force | Where-Object Length -gt 2GB |
  Sort-Object Length -Descending | Select-Object -First 20 | ForEach-Object { $out.Add(("{0,9:N2}  {1}  {2:yyyy-MM-dd HH:mm}" -f ($_.Length/1GB), $_.FullName, $_.LastWriteTime)) }
$dir = 'C:\Github\Sports-Betting\data\reports\disk'; New-Item -ItemType Directory -Force -Path $dir | Out-Null
$file = Join-Path $dir ("disk-{0}.txt" -f (Get-Date -Format yyyyMMddTHHmmss))
$out | Set-Content -Encoding UTF8 $file
$out | ForEach-Object { Write-Host $_ }
Write-Host "Saved: $file"
