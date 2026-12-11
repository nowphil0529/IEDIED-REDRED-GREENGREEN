# Export radial velocity profiles in the orifice from a finished WP1 case (no new solve).
# Opens <CaseDir>\wp1.cas.h5 + wp1.dat.h5 in Fluent (no GUI), makes radial lines at x = 0.25, 0.5, 1.0, 1.5, 2.0 mm
# from the orifice front face (axis -> local wall) and writes one CSV per line: r_mm, u_axial_m_s.
#   powershell -ExecutionPolicy Bypass -File export_profiles.ps1 -CaseDir C:\cfdwork\ied-worker\work\D01_sharp_T00\case -Edge sharp -TempC 0
# Output: C:\cfdwork\profiles_out\<edge>_<T>C_x<x>.csv (+ export_profiles.log). Takes 1-3 minutes per case.
# The ANSYS lock (Global\cfdwork-ansys-job) is held while Fluent runs, so the IED worker waits instead of starting Fluent.
param([Parameter(Mandatory = $true)][string]$CaseDir,
      [Parameter(Mandatory = $true)][ValidateSet('sharp', 'chamfer', 'round')][string]$Edge,
      [Parameter(Mandatory = $true)][int]$TempC,
      [double]$ChamferDeg = 45.0,
      [string]$OutDir = 'C:\cfdwork\profiles_out')
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $OutDir, 'C:\cfdwork\tmp' | Out-Null
$log = Join-Path $OutDir 'export_profiles.log'
function Log($m) { $l = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + "  $m"; Write-Host $l; Add-Content -Path $log -Value $l }

$cas = Join-Path $CaseDir 'wp1.cas.h5'
if (-not (Test-Path $cas)) { Log "ERROR: $cas not found. Check the folder (it must hold wp1.cas.h5 and wp1.dat.h5)."; exit 1 }
if (-not (Test-Path (Join-Path $CaseDir 'wp1.dat.h5'))) { Log "ERROR: wp1.dat.h5 not found in $CaseDir"; exit 1 }

# Fluent: newest AWP_ROOTxxx
$roots = Get-ChildItem Env: | Where-Object { $_.Name -match '^AWP_ROOT(\d{3})$' } | Sort-Object Name -Descending
$fluent = $null
foreach ($r in $roots) { $f = Join-Path $r.Value 'fluent\ntbin\win64\fluent.exe'; if (Test-Path $f) { $fluent = $f; break } }
if (-not $fluent) { Log 'ERROR: fluent.exe not found (no AWP_ROOTxxx variable).'; exit 1 }
Log "Fluent: $fluent"

# local wall radius (mm): chamfer / round widen the entrance for x < 0.4 mm
function WallR([double]$x) {
    $e = 0.4; $ro = 1.0
    if ($Edge -eq 'chamfer' -and $x -lt $e) { return $ro + ($e - $x) * [math]::Tan($ChamferDeg * [math]::PI / 180) }
    if ($Edge -eq 'round' -and $x -lt $e) { return $ro + $e - [math]::Sqrt($e * $e - ($e - $x) * ($e - $x)) }
    return $ro
}
$xs = @(0.25, 0.5, 1.0, 1.5, 2.0)
$tmp = 'C:\cfdwork\tmp\prof_' + [guid]::NewGuid().ToString('N').Substring(0, 8)
New-Item -ItemType Directory -Force $tmp | Out-Null
$jou = @("/file/read-case-data `"$($cas -replace '\\', '/')`"")
foreach ($x in $xs) {
    $tag = ('{0:0.0#}' -f $x).Replace('.', 'p')
    $xl = if ($x -ge 2.0) { 1.999 } else { $x }          # x = 2.0 is the exit plane (on the back face): take 1 um inside
    $rw = (WallR $xl) * 0.99999
    $jou += ('/surface/line-surface prof_{0} {1:0.#########} 0 {1:0.#########} {2:0.#########}' -f $tag, ($xl * 1e-3), ($rw * 1e-3))
    $jou += "/file/export/ascii `"$(($tmp + "\raw_$tag.csv") -replace '\\', '/')`" prof_$tag () yes axial-velocity velocity-magnitude q yes"
}
$jou += '/exit yes'
$jouFile = Join-Path $tmp 'export.jou'
Set-Content -Path $jouFile -Value $jou -Encoding ascii

$mtx = New-Object System.Threading.Mutex($false, 'Global\cfdwork-ansys-job')
$got = $false
try { $got = $mtx.WaitOne(0) } catch [System.Threading.AbandonedMutexException] { $got = $true }
if (-not $got) { Log 'ERROR: an ANSYS job is running on this laptop (IED/CAE worker). Try again when it is finished.'; exit 1 }
try {
    Log "case $CaseDir, edge $Edge, $TempC C: running Fluent (no GUI)"
    $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
    $p = Start-Process -FilePath $fluent -ArgumentList '2ddp', '-g', '-t2', '-i', "`"$jouFile`"" -WorkingDirectory $tmp -PassThru -Wait -NoNewWindow
    Log "Fluent exit code $($p.ExitCode)"
} finally { $mtx.ReleaseMutex() }

$ok = 0
foreach ($x in $xs) {
    $tag = ('{0:0.0#}' -f $x).Replace('.', 'p')
    $raw = Join-Path $tmp "raw_$tag.csv"
    $name = '{0}_{1}C_x{2}.csv' -f $Edge, $TempC, ('{0:0.0#}' -f $x)
    if (-not (Test-Path $raw)) { Log "ERROR: no export for x = $x mm"; continue }
    $lines = Get-Content $raw | Where-Object { $_.Trim() }
    $head = $lines[0].Split(',') | ForEach-Object { $_.Trim() }
    $iy = [array]::IndexOf($head, 'y-coordinate'); $iu = [array]::IndexOf($head, 'axial-velocity')
    if ($iy -lt 0 -or $iu -lt 0) { Log "ERROR: columns not found in $raw ($($head -join ' | '))"; continue }
    $rows = foreach ($l in $lines[1..($lines.Count - 1)]) {
        $c = $l.Split(','); [pscustomobject]@{ r = [double]$c[$iy] * 1000.0; u = [double]$c[$iu] }
    }
    $out = @('r_mm,u_axial_m_s') + ($rows | Sort-Object r -Unique | ForEach-Object { '{0:0.000000},{1:0.000000}' -f $_.r, $_.u })
    Set-Content -Path (Join-Path $OutDir $name) -Value $out -Encoding ascii
    Copy-Item $raw (Join-Path $OutDir ($name -replace '\.csv$', '_fluent_raw.csv')) -Force
    Log ("{0}: {1} points, r {2:0.000}-{3:0.000} mm" -f $name, $rows.Count, ($rows | Measure-Object r -Minimum).Minimum, ($rows | Measure-Object r -Maximum).Maximum)
    $ok++
}
Log "done: $ok / $($xs.Count) files in $OutDir"
if ($ok -ne $xs.Count) { exit 1 }
