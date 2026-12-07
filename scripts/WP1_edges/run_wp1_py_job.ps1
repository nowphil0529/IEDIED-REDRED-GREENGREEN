# WP1 job, PyFluent route (kept for an independent mesh check; the main route is run_wp1_job.ps1 = Workbench).
# Chamber - bore - orifice - chamber, one edge shape at one oil temperature (fixed Q).
# mesh (pure Python, wp1_mesh.py) -> PyFluent batch (wp1_fluent.py) -> result.json / summary.csv / notes.md
# Job params: edge (sharp|chamfer|round), T_C, rho, mu, Q, level (mesh, default 1.0), processors, max_iterations
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$ErrorActionPreference = 'Continue'   # python writes to stderr; PS 5.1 would stop on it. Failures are checked by exit code.
$job = Read-JsonFile $JobFile
$pr = $job.params
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:LogFile = Join-Path $OutDir 'run_wp1.log'
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
$status = 'Failed'; $notes = @(); $r = $null; $mi = $null
$level = if ($pr.level) { $pr.level } else { 1.0 }

try {
    $py = Get-PyFluentPython -Install -LogTo (Join-Path $OutDir 'pip_install.txt')
    Write-Log "python: $py"
    $case = Join-Path $WorkDir 'case'
    if (Test-Path $case) { Remove-Item -Recurse -Force $case }
    New-Item -ItemType Directory -Force $case | Out-Null

    $minfo = & $py "$PSScriptRoot\wp1_mesh.py" "$case\mesh.msh" --edge $pr.edge --level $level
    if ($LASTEXITCODE -ne 0) { throw 'wp1_mesh.py failed' }
    $minfo = @($minfo)[-1]
    Write-Utf8File (Join-Path $OutDir 'mesh_info.json') ($minfo + "`r`n")
    $mi = $minfo | ConvertFrom-Json
    Write-Log "mesh: $minfo"

    Write-JsonFile "$case\params.json" $pr
    $t0 = Get-Date
    & $py "$PSScriptRoot\wp1_fluent.py" $case "$case\params.json" *> (Join-Path $OutDir 'fluent_stdout.txt')
    $code = $LASTEXITCODE
    Stop-AnsysProcesses -Since $t0 | Out-Null
    foreach ($f in 'iterations.csv', 'residuals.csv', 'axis.csv', 'walls.csv', 'fluent_log.txt') { if (Test-Path "$case\$f") { Copy-Item "$case\$f" $OutDir -Force } }
    $r = Read-JsonFile "$case\result.json"
    if (-not $r) { throw "no result.json (python exit $code)" }
    if (-not $r.ok) { throw "Fluent run failed: $($r.error)" }
    if ($r.converged) { $status = 'Done' }
    elseif ($r.dp_spread_last500_pct -lt 0.5) { $status = 'Done'; $notes += ('수렴 기준 미달({0}), 마지막 500회 dp 변동 {1:F3} % → 평균값 사용' -f $r.state, [double]$r.dp_spread_last500_pct) }
    else { $status = 'Unconverged'; $notes += ('수렴하지 않음({0}), 마지막 500회 dp 변동 {1:F2} %. 비정상 계산 필요' -f $r.state, [double]$r.dp_spread_last500_pct) }
    if ($r.outlet_reverse_flow) { $notes += '출구에 역류 있음 (u_out_min < 0)' }
} catch { $notes += "실패: $($_.Exception.Message)"; Write-Log "FAILED: $($_.Exception.Message)" }

$res = [ordered]@{ status = $status; edge = $pr.edge; T_C = $pr.T_C; cells = $(if ($mi) { $mi.cells }); ansys = $env:CAE_ANSYS_NAME; notes = $notes }
if ($r -and $r.ok) {
    foreach ($k in 'Re_D', 'dp_tap_Pa', 'Cd', 'C', 'F_N', 'p_back_Pa', 'dp_back_Pa', 'dp_ch_Pa', 'F_ch_N', 'u_out_min', 'mass_imbalance_pct',
                   'state', 'dp_spread_last500_pct', 'iterations', 'minutes') { $res[$k] = $r.$k }
    Write-Utf8File (Join-Path $OutDir 'summary.csv') ("edge,T_C,cells,Re_D,dp_tap_Pa,Cd,C,F_N,dp_back_Pa,dp_ch_Pa,state,iterations,minutes`r`n" +
        ('{0},{1},{2},{3:F2},{4:F2},{5:F5},{6:F5},{7:F3},{8:F2},{9:F2},{10},{11},{12:F2}' -f $pr.edge, $pr.T_C, $mi.cells, [double]$r.Re_D,
         [double]$r.dp_tap_Pa, [double]$r.Cd, [double]$r.C, [double]$r.F_N, [double]$r.dp_back_Pa, [double]$r.dp_ch_Pa, $r.state, $r.iterations,
         [double]$r.minutes) + "`r`n")
}
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]$res)
$md = @("# WP1: $($pr.edge) 입구, $($pr.T_C) °C", '',
        "- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 $level, 셀 $(if ($mi) { $mi.cells })",
        "- 오일: 밀도 $($pr.rho) kg/m³, 점도 $($pr.mu) Pa·s. 유량 $($pr.Q) m³/s 고정",
        '- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)')
if ($r -and $r.ok) { $md += ('- 결과: Δp_tap {0:F0} Pa, Cd {1:F4}, F {2:F2} N, Re_D {3:F0}, 반복 {4} ({5})' -f
                            [double]$r.dp_tap_Pa, [double]$r.Cd, [double]$r.F_N, [double]$r.Re_D, $r.iterations, $r.state)
                     $md += ('- 확인: 뒷면 평균 기준 Δp {0:F0} Pa (탭 대비 {1:F2} %), 챔버 사이 Δp {2:F0} Pa (참고), 질량 불균형 {3:F4} %' -f
                            [double]$r.dp_back_Pa, (([double]$r.dp_back_Pa / [double]$r.dp_tap_Pa - 1) * 100), [double]$r.dp_ch_Pa, [double]$r.mass_imbalance_pct) }
foreach ($n in $notes) { $md += "- $n" }
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
if ($status -ne 'Done') { exit 1 }
