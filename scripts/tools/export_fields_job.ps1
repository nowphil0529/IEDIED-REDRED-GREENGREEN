# Worker job: export the solved field of a finished WP1 case (no new solve), for the separation / viscous loss split.
# Opens <case_dir>\wp1.cas.h5 + wp1.dat.h5 in Fluent (no GUI, TUI journal), then writes into the job's out folder:
#   <tag>_cells.csv.gz  cell-centre values in the fluid zone (gzip: the plain CSV is ~20 MB, over the 20 MB commit limit)
#   <tag>_walls.csv     face-centre values on wall-orifice, wall, face-back, tap-up, tap-dn
#   result.json         status, Cd recomputed from the tap pressures vs the reported Cd, row counts, fields found
# Every quantity is exported by its own command (a wrong field name then loses one column, not the whole file),
# and the files are merged row by row after checking that x and y agree.
# Job params: case_id (e.g. D23_round_T20), tag (e.g. D23), case_dir (optional; default <worker home>\work\<case_id>\case),
#             rho [kg/m3], Q [m3/s], Cd_expected
# The worker already holds the ANSYS lock while this runs, so this script does not take it.
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$ErrorActionPreference = 'Continue'
$job = Read-JsonFile $JobFile
$pr = $job.params
New-Item -ItemType Directory -Force $OutDir, C:\cfdwork\tmp, C:\cfdwork\home | Out-Null
$script:LogFile = Join-Path $OutDir 'export_fields.log'
if (Test-NonAsciiPath $env:TEMP) { $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
if (Test-NonAsciiPath $env:USERPROFILE) { $env:USERPROFILE = 'C:\cfdwork\home' }     # Fluent with a Korean user name
$t0 = Get-Date
$res = [ordered]@{ status = 'Failed'; case_id = $pr.case_id; tag = $pr.tag; computer = $env:COMPUTERNAME }
function Save-Result { Write-JsonFile (Join-Path $OutDir 'result.json') $res }
function Fail([string]$m) { Write-Log "ERROR: $m"; $res.error = $m; Save-Result; exit 1 }

# ---- case files
$caseDir = if ($pr.case_dir) { $pr.case_dir } else { Join-Path (Join-Path (Get-WorkerHome) 'work') "$($pr.case_id)\case" }
$res.case_dir = $caseDir
$cas = Join-Path $caseDir 'wp1.cas.h5'; $dat = Join-Path $caseDir 'wp1.dat.h5'
if (-not (Test-Path $cas)) { Fail "$cas not found" }
if (-not (Test-Path $dat)) { Fail "$dat not found" }
$res.case_written = (Get-Item $dat).LastWriteTime.ToString('s')
Write-Log "case $caseDir (data written $($res.case_written))"

# ---- Fluent
$roots = @()
if ($env:CAE_ANSYS_ROOT) { $roots += $env:CAE_ANSYS_ROOT }
$roots += @(Get-AnsysInstalls | ForEach-Object { $_.Root })
$fluent = $null
foreach ($r in $roots) { $f = Join-Path $r 'fluent\ntbin\win64\fluent.exe'; if (Test-Path $f) { $fluent = $f; break } }
if (-not $fluent) { Fail 'fluent.exe not found' }
Write-Log "Fluent: $fluent"

# ---- journal
$tmp = Join-Path $WorkDir 'fl'
New-Item -ItemType Directory -Force $tmp | Out-Null
function FwdPath([string]$p) { return ($p -replace '\\', '/') }
# x-/y-velocity and x-/y-wall-shear are not valid names in the axisymmetric WP1 cases ("invalid command"),
# and an invalid name halts the whole journal, so they are written after everything else (kept for planar cases).
$cellQ = @('cell-volume', 'axial-velocity', 'radial-velocity', 'strain-rate-mag',
           'pressure', 'total-pressure', 'density', 'viscosity-lam', 'x-velocity', 'y-velocity')
$wallQ = @('pressure', 'wall-shear', 'axial-wall-shear', 'radial-wall-shear', 'x-wall-shear', 'y-wall-shear')
$walls = 'wall-orifice wall face-back tap-up tap-dn'
$jou = @("/file/read-case-data `"$(FwdPath $cas)`"")
foreach ($s in 'tap-up', 'tap-dn') {
    $jou += "/report/surface-integrals/area-weighted-avg $s () pressure yes `"$(FwdPath (Join-Path $tmp "p_$s.txt"))`""
}
# The cell zone 'fluid' is not a surface in the WP1 cases: make a zone surface of it first.
$jou += '/surface/zone-surface x-cells fluid'
# Prompts (2026 R1): surfaces () / comma delimiter? yes / quantities q / cell-centered? yes.
# Tested on D09: answering "no" last gives node values (103,286 rows), "yes" gives cell centres (102,156 rows).
$planarOnly = @('x-velocity', 'y-velocity', 'x-wall-shear', 'y-wall-shear')
$cellLine = { param($q) "/file/export/ascii `"$(FwdPath (Join-Path $tmp "c_$q.csv"))`" x-cells () yes $q q yes" }
$wallLine = { param($q) "/file/export/ascii `"$(FwdPath (Join-Path $tmp "w_$q.csv"))`" $walls () yes $q q yes" }   # face centres
foreach ($q in $cellQ) { if ($planarOnly -notcontains $q) { $jou += & $cellLine $q } }
foreach ($q in $wallQ) { if ($planarOnly -notcontains $q) { $jou += & $wallLine $q } }
# planar-only names at the very end: on an axisymmetric case the journal stops at the first of them
foreach ($q in $cellQ) { if ($planarOnly -contains $q) { $jou += & $cellLine $q } }
foreach ($q in $wallQ) { if ($planarOnly -contains $q) { $jou += & $wallLine $q } }
$jou += '/exit yes'
$jouFile = Join-Path $tmp 'export.jou'
Set-Content -Path $jouFile -Value $jou -Encoding ascii
$nproc = if ($pr.processors) { [int]$pr.processors } else { 2 }
Write-Log "running Fluent 2ddp -g -t$nproc ($($jou.Count) journal lines)"
$p = Start-Process -FilePath $fluent -ArgumentList '2ddp', '-g', "-t$nproc", '-i', "`"$jouFile`"" -WorkingDirectory $tmp `
    -PassThru -Wait -NoNewWindow -RedirectStandardOutput (Join-Path $tmp 'fluent_stdout.txt') -RedirectStandardError (Join-Path $tmp 'fluent_stderr.txt')
Write-Log "Fluent exit code $($p.ExitCode)"
foreach ($f in 'fluent_stdout.txt', 'fluent_stderr.txt') {
    $src = Join-Path $tmp $f
    if (Test-Path $src) {
        $txt = Get-Content $src -Raw -ErrorAction SilentlyContinue
        if ($txt -and $txt.Length -gt 300000) { $txt = $txt.Substring($txt.Length - 300000) }
        if ($txt) { Write-Utf8File (Join-Path $OutDir $f) $txt }
    }
}

# ---- Cd from the tap pressures (same definition as the solve: Cd = Q / (A_o sqrt(2 dp / rho)))
function Read-Avg([string]$file, [string]$surf) {
    if (-not (Test-Path $file)) { return $null }
    foreach ($l in Get-Content $file) {
        if ($l -match ('^\s*' + [regex]::Escape($surf) + '\s+([-+0-9.eE]+)\s*$')) { return [double]$Matches[1] }
    }
    return $null
}
$pu = Read-Avg (Join-Path $tmp 'p_tap-up.txt') 'tap-up'
$pd = Read-Avg (Join-Path $tmp 'p_tap-dn.txt') 'tap-dn'
$res.p_up_Pa = $pu; $res.p_dn_Pa = $pd
if ($null -ne $pu -and $null -ne $pd -and $pr.rho -and $pr.Q) {
    $dp = $pu - $pd
    $res.dp_tap_Pa = $dp
    $res.Cd = [double]$pr.Q / ([math]::PI * 0.001 * 0.001 * [math]::Sqrt(2.0 * $dp / [double]$pr.rho))
    $res.Cd_expected = $pr.Cd_expected
    if ($pr.Cd_expected) { $res.Cd_dev_pct = ($res.Cd - [double]$pr.Cd_expected) / [double]$pr.Cd_expected * 100.0 }
    Write-Log ("Cd from taps {0:0.0000} (report {1}), dp {2:0.0} Pa" -f $res.Cd, $pr.Cd_expected, $dp)
} else { Write-Log 'tap pressures not read: Cd not checked' }

# ---- merge the one-quantity files (columns: cellnumber, x-coordinate, y-coordinate, <quantity>)
function Merge-Files([string]$prefix, [string[]]$quantities) {
    $base = $null; $cols = @(); $data = @(); $skipped = @()
    foreach ($q in $quantities) {
        $f = Join-Path $tmp "$prefix$q.csv"
        if (-not (Test-Path $f)) { $skipped += "$q (no file)"; continue }
        $lines = @([IO.File]::ReadAllLines($f) | Where-Object { $_.Trim() })
        if ($lines.Count -lt 2) { $skipped += "$q (empty)"; continue }
        $head = @($lines[0].Split(',') | ForEach-Object { $_.Trim() })
        $iq = [array]::IndexOf($head, $q); $ix = [array]::IndexOf($head, 'x-coordinate'); $iy = [array]::IndexOf($head, 'y-coordinate')
        if ($iq -lt 0 -or $ix -lt 0 -or $iy -lt 0) { $skipped += "$q (columns: $($head -join ' '))"; continue }
        $n = $lines.Count - 1
        $xy = New-Object 'string[]' $n; $v = New-Object 'string[]' $n
        for ($i = 0; $i -lt $n; $i++) {
            $c = $lines[$i + 1].Split(',')
            $xy[$i] = $c[$ix].Trim() + ',' + $c[$iy].Trim(); $v[$i] = $c[$iq].Trim()
        }
        if ($null -eq $base) { $base = $xy }
        elseif ($xy.Count -ne $base.Count) { $skipped += "$q (rows $($xy.Count) vs $($base.Count))"; continue }
        else {
            $bad = 0
            for ($i = 0; $i -lt $n; $i++) { if ($xy[$i] -ne $base[$i]) { $bad++ } }
            if ($bad) { $skipped += "$q ($bad rows with other x, y)"; continue }
        }
        $cols += $q; $data += , $v
    }
    return [pscustomobject]@{ Base = $base; Cols = $cols; Data = $data; Skipped = $skipped }
}
function Write-Merged($m, [string]$path, [switch]$Gzip) {
    $fs = [IO.File]::Create($path)
    $stream = if ($Gzip) { New-Object IO.Compression.GZipStream($fs, [IO.Compression.CompressionMode]::Compress) } else { $fs }
    $w = New-Object IO.StreamWriter($stream, (New-Object Text.UTF8Encoding $false))
    $w.WriteLine('x-coordinate,y-coordinate,' + ($m.Cols -join ','))
    for ($i = 0; $i -lt $m.Base.Count; $i++) {
        $sb = New-Object Text.StringBuilder($m.Base[$i])
        foreach ($d in $m.Data) { [void]$sb.Append(',').Append($d[$i]) }
        $w.WriteLine($sb.ToString())
    }
    $w.Close()
}
$tag = if ($pr.tag) { $pr.tag } else { $pr.case_id }
$mc = Merge-Files 'c_' $cellQ
$mw = Merge-Files 'w_' $wallQ
$res.cell_rows = if ($mc.Base) { $mc.Base.Count } else { 0 }
$res.cell_fields = $mc.Cols; $res.cell_skipped = $mc.Skipped
$res.wall_rows = if ($mw.Base) { $mw.Base.Count } else { 0 }
$res.wall_fields = $mw.Cols; $res.wall_skipped = $mw.Skipped
Write-Log "cells: $($res.cell_rows) rows, fields $($mc.Cols -join ' '); skipped: $($mc.Skipped -join '; ')"
Write-Log "walls: $($res.wall_rows) rows, fields $($mw.Cols -join ' '); skipped: $($mw.Skipped -join '; ')"
if ($res.cell_rows -gt 0) { Write-Merged $mc (Join-Path $OutDir "$($tag)_cells.csv.gz") -Gzip }
if ($res.wall_rows -gt 0) { Write-Merged $mw (Join-Path $OutDir "$($tag)_walls.csv") }
# keep the Fluent raw wall files (small) for checking; the raw cell files are not committed (size)
foreach ($f in Get-ChildItem $tmp -Filter 'w_*.csv') { Copy-Item $f.FullName (Join-Path $OutDir "raw_$($f.Name)") }
foreach ($f in Get-ChildItem $tmp -Filter 'p_*.txt') { Copy-Item $f.FullName (Join-Path $OutDir $f.Name) }

$need = @('cell-volume', 'strain-rate-mag', 'pressure', 'total-pressure', 'density', 'viscosity-lam')
$missing = @($need | Where-Object { $mc.Cols -notcontains $_ })
if (-not ($mc.Cols -contains 'x-velocity' -or $mc.Cols -contains 'axial-velocity')) { $missing += 'x/axial-velocity' }
if (-not ($mc.Cols -contains 'y-velocity' -or $mc.Cols -contains 'radial-velocity')) { $missing += 'y/radial-velocity' }
if (-not ($mw.Cols -contains 'pressure')) { $missing += 'wall pressure' }
if (-not ($mw.Cols -contains 'wall-shear')) { $missing += 'wall-shear' }
$res.missing = $missing
$res.minutes = [math]::Round(((Get-Date) - $t0).TotalMinutes, 2)
if ($res.cell_rows -gt 0 -and $res.wall_rows -gt 0 -and -not $missing.Count) { $res.status = 'Done' }
else { $res.error = "missing: $($missing -join ', '); cells $($res.cell_rows) rows, walls $($res.wall_rows) rows" }
Save-Result
Write-Log "status $($res.status) in $($res.minutes) min"
$notes = @("# $tag 유동장 내보내기 (새 계산 없음)", '',
    "- 케이스: $caseDir ($($env:COMPUTERNAME)), data 저장 $($res.case_written)",
    ("- Cd(탭 압력으로 다시 계산) {0}, 보고서 {1}" -f $res.Cd, $pr.Cd_expected),
    "- 셀 $($res.cell_rows)개: $($mc.Cols -join ', ') → $($tag)_cells.csv.gz (셀 중심, gzip)",
    "- 벽 면 $($res.wall_rows)개: $($mw.Cols -join ', ') → $($tag)_walls.csv (면 중심, $walls)",
    "- 빠진 항목: $(if ($missing.Count) { $missing -join ', ' } else { '없음' })")
Write-Utf8File (Join-Path $OutDir 'notes.md') ($notes -join "`r`n")
if ($res.status -ne 'Done') { exit 1 }
exit 0
