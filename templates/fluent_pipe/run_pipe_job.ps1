# Fluent check job for the worker: laminar pipe flow (2D axisymmetric) vs Hagen-Poiseuille.
# Use it as the pattern for real Fluent jobs: mesh (pure Python) -> PyFluent batch -> result.json / summary.csv / notes.md.
# Job params: R_mm, L_mm, nx, ny, planes_mm [x1, x2], rho, mu, U, processors (default 2), max_iterations
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$ErrorActionPreference = 'Continue'   # python and pip write to stderr; PS 5.1 would stop on it. Failures are checked by exit code.
$job = Read-JsonFile $JobFile
$pr = $job.params
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:LogFile = Join-Path $OutDir 'run_pipe.log'
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
$status = 'Failed'; $notes = @(); $r = $null; $mi = $null

try {
    $py = Get-PyFluentPython -Install -LogTo (Join-Path $OutDir 'pip_install.txt')
    Write-Log "python: $py"
    $case = Join-Path $WorkDir 'case'
    if (Test-Path $case) { Remove-Item -Recurse -Force $case }
    New-Item -ItemType Directory -Force $case | Out-Null

    $minfo = & $py "$PSScriptRoot\pipe_mesh.py" "$case\mesh.msh" --R $pr.R_mm --L $pr.L_mm --nx $pr.nx --ny $pr.ny --planes ($pr.planes_mm -join ',')
    if ($LASTEXITCODE -ne 0) { throw 'pipe_mesh.py failed' }
    $minfo = @($minfo)[-1]
    Write-Utf8File (Join-Path $OutDir 'mesh_info.json') ($minfo + "`r`n")
    $mi = $minfo | ConvertFrom-Json
    Write-Log "mesh: $minfo"

    Write-JsonFile "$case\params.json" $pr
    $t0 = Get-Date
    & $py "$PSScriptRoot\pipe_fluent.py" $case "$case\params.json" *> (Join-Path $OutDir 'fluent_stdout.txt')
    $code = $LASTEXITCODE
    Stop-AnsysProcesses -Since $t0 | Out-Null
    foreach ($f in 'iterations.csv', 'fluent_log.txt') { if (Test-Path "$case\$f") { Copy-Item "$case\$f" $OutDir -Force } }
    $r = Read-JsonFile "$case\result.json"
    if (-not $r) { throw "no result.json (python exit $code)" }
    if (-not $r.ok) { throw "Fluent run failed: $($r.error)" }
    if ($r.converged) { $status = 'Done' } else { $notes += "반복 $($r.iterations)회 안에 수렴 기준(변화 1e-5)을 만족하지 못함" }
} catch { $notes += "실패: $($_.Exception.Message)"; Write-Log "FAILED: $($_.Exception.Message)" }

$res = [ordered]@{ status = $status; cells = $(if ($mi) { $mi.cells }); ansys = $env:CAE_ANSYS_NAME; notes = $notes }
if ($r -and $r.ok) {
    foreach ($k in 'Re', 'dp_Pa', 'dp_theory_Pa', 'dp_ratio', 'u_max', 'u_max_ratio', 'mass_imbalance_pct', 'iterations', 'minutes') { $res[$k] = $r.$k }
    Write-Utf8File (Join-Path $OutDir 'summary.csv') ("cells,Re,dp_Pa,dp_theory_Pa,dp_ratio,u_max,u_max_ratio,iterations,minutes`r`n" +
        ('{0},{1:F2},{2:F3},{3:F3},{4:F5},{5:F5},{6:F5},{7},{8:F2}' -f $mi.cells, [double]$r.Re, [double]$r.dp_Pa, [double]$r.dp_theory_Pa,
         [double]$r.dp_ratio, [double]$r.u_max, [double]$r.u_max_ratio, $r.iterations, [double]$r.minutes) + "`r`n")
}
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]$res)
$md = @('# Fluent 점검: 원관 층류 (축대칭) vs Hagen-Poiseuille', '',
        "- 원관 반지름 $($pr.R_mm) mm, 길이 $($pr.L_mm) mm, 격자 $($pr.nx) x $($pr.ny), 밀도 $($pr.rho) kg/m³, 점도 $($pr.mu) Pa·s, 평균 속도 $($pr.U) m/s",
        "- 압력 강하는 x = $($pr.planes_mm[0]) mm, $($pr.planes_mm[1]) mm 단면 평균 압력 차. 이론 dp = 8 μ U Δx / R², 중심 속도 2U")
if ($r -and $r.ok) { $md += ('- 결과: dp {0:F2} Pa (이론 {1:F2}, 비 {2:F4}), u_max/2U {3:F4}, Re {4:F1}, 반복 {5}' -f
                            [double]$r.dp_Pa, [double]$r.dp_theory_Pa, [double]$r.dp_ratio, [double]$r.u_max_ratio, [double]$r.Re, $r.iterations) }
foreach ($n in $notes) { $md += "- $n" }
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
if ($status -ne 'Done') { exit 1 }
