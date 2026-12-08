# Print the Fluent solver settings of a saved case (read-only). Written for the D09 convergence check (docs, 2026-12-08).
# Example:
#   powershell -ExecutionPolicy Bypass -File scripts\tools\dump_fluent_settings.ps1 `
#     -Case C:\cfdwork\ied-worker\work\D01_sharp_T00\case\wb\wp1_files\dp0\FFF\Fluent\FFF-1.cas.h5 `
#     -Fluent 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'
# Output: <case folder>\fluent_settings.txt (or -Out). Stop the worker first: the student license allows one session.
param([Parameter(Mandatory = $true)][string]$Case, [Parameter(Mandatory = $true)][string]$Fluent, [string]$Out = '')
$ErrorActionPreference = 'Stop'
if (-not (Test-Path $Case)) { throw "case not found: $Case" }
if (-not (Test-Path $Fluent)) { throw "fluent.exe not found: $Fluent" }
if (-not $Out) { $Out = Join-Path (Split-Path $Case) 'fluent_settings.txt' }
$tmp = Join-Path $env:TEMP ('flq_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force $tmp | Out-Null
$py = (Join-Path $PSScriptRoot 'dump_fluent_settings.py') -replace '\\', '/'
$jou = Join-Path $tmp 'dump.jou'
[IO.File]::WriteAllText($jou, "/file/read-journal `"$py`"`n/exit yes`n", (New-Object Text.UTF8Encoding $false))
$env:FLQ_CASE = (Resolve-Path $Case).Path
$env:FLQ_OUT = $Out
if (Test-Path $Out) { Remove-Item $Out }
$p = Start-Process -FilePath $Fluent -ArgumentList '2ddp', '-g', '-t1', '-hidden', '-i', $jou -PassThru -WorkingDirectory $tmp
if (-not $p.WaitForExit(600000)) { $p.Kill(); throw 'Fluent did not finish in 10 minutes' }
if (-not (Test-Path $Out)) { throw "no output; see the Fluent transcript in $tmp" }
Get-Content $Out
Write-Host "written: $Out"
