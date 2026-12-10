# WP1 job for the worker, Workbench route: one edge shape at one oil temperature (fixed Q).
# RunWB2 -B -R wp1_wb.wbjn : SpaceClaim geometry -> Meshing -> Fluent Setup -> Fluent Solution (one .wbpj per job)
# Job params: edge (sharp|chamfer|round), T_C, rho, mu, Q, level (mesh, default 1.0), processors, max_iterations,
#             keep_images (mesh pictures into the results)
# The Workbench project stays on the worker: <work>\case\wb\wp1.wbpj (open it in Workbench for pictures / Case & Data).
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$ErrorActionPreference = 'Continue'
$job = Read-JsonFile $JobFile
$pr = $job.params
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:LogFile = Join-Path $OutDir 'run_wp1.log'
New-Item -ItemType Directory -Force C:\cfdwork\tmp, C:\cfdwork\home | Out-Null
if (Test-NonAsciiPath $env:TEMP) { $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
if (-not $env:WP1_KEEP_PROFILE -and (Test-NonAsciiPath $env:USERPROFILE)) { $env:USERPROFILE = 'C:\cfdwork\home' }     # Fluent with a Korean user name
$status = 'Failed'; $notes = @(); $r = $null; $mi = $null
$level = if ($pr.level) { $pr.level } else { 1.0 }
$case = Join-Path $WorkDir 'case'

# ---- progress: one small file per job on the "progress" branch (read on the MacBook by scripts/tools/ied_status.py).
# Separate clone, so it never touches the worker's repo / queue clones. Failures are only logged.
$script:Prog = @{ Dir = Join-Path (Get-WorkerHome) 'progress'; Last = ''; LastPush = [datetime]::MinValue; Ok = $true }
function Send-Progress([string]$Stage, [string]$Detail, [switch]$Force) {
    if (-not $script:Prog.Ok) { return }
    $txt = "$Stage|$Detail"
    if ($txt -eq $script:Prog.Last) { return }
    $stageChanged = $Stage -ne ($script:Prog.Last -split '\|')[0]
    if (-not $Force -and -not $stageChanged -and ((Get-Date) - $script:Prog.LastPush).TotalMinutes -lt 3) { return }
    try {
        $d = $script:Prog.Dir
        if (-not (Test-Path (Join-Path $d '.git'))) {
            $url = (& git -C "$PSScriptRoot\..\.." remote get-url origin 2>$null)
            if (Test-Path $d) { Remove-Item -Recurse -Force $d }
            New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null
            $c = Invoke-Git (Split-Path $d) @('clone', '-q', '--depth', '1', '--single-branch', '-b', 'progress', $url, $d)
            if ($c.Code -ne 0) { $script:Prog.Ok = $false; Write-Log "progress clone failed: $($c.Out)"; return }
        }
        # the fresh clone has no author: without a global git identity the commit fails and nothing is reported
        $rp = (Get-WorkerPaths).Repo
        foreach ($k in 'user.name', 'user.email') {
            if (-not (& git -C $d config $k 2>$null)) { $v = (& git -C $rp config $k 2>$null); if ($v) { & git -C $d config $k $v } }
        }
        Invoke-Git $d @('pull', '-q', '--rebase', 'origin', 'progress') | Out-Null
        $wcfg = Read-JsonFile (Get-WorkerPaths).Config
        $who = if ($wcfg -and $wcfg.name) { $wcfg.name } else { "$env:USERNAME (direct)" }
        Write-JsonFile (Join-Path $d "jobs\$($job.id).json") ([pscustomobject][ordered]@{
            id = $job.id; worker = $who; computer = $env:COMPUTERNAME; ansys = $env:CAE_ANSYS_NAME; stage = $Stage; detail = $Detail
            started = $script:JobStart.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'); updated = (Get-NowIso) })
        Invoke-Git $d @('add', '-A') | Out-Null
        $cm = Invoke-Git $d @('commit', '-q', '-m', "Progress $($job.id): $Stage $Detail")
        if ($cm.Code -ne 0) { Write-Log "progress commit failed: $($cm.Out)" }
        for ($i = 1; $i -le 4; $i++) {
            if ((Invoke-Git $d @('push', '-q', 'origin', 'HEAD:progress')).Code -eq 0) { break }
            Start-Sleep (2 * $i)
            Invoke-Git $d @('pull', '-q', '--rebase', 'origin', 'progress') | Out-Null
        }
        $script:Prog.Last = $txt; $script:Prog.LastPush = Get-Date
    } catch { Write-Log "progress failed: $_" }
}

# stage of the running Workbench job, from the files it writes
function Get-Stage {
    $wbl = if (Test-Path "$case\wb.log") { Get-Content "$case\wb.log" -Raw } else { '' }
    if (Test-Path "$case\solve_done.txt") { return @('post', 'saving results') }
    if ($wbl -match 'setup journal done') {
        if (Test-Path "$case\iterations.csv") { return @('solve', 'done iterating') }
        $sl = if (Test-Path "$case\fl_solve.log") { @(Get-Content "$case\fl_solve.log" -Tail 1) } else { @() }
        if ($sl.Count -and $sl[0] -match 'it (\d+): dp_tap ([-\d.]+) Pa') { return @('solve', ('iteration {0}, dp_tap {1:F0} Pa' -f $Matches[1], [double]$Matches[2])) }
        return @('solve', 'starting Fluent')
    }
    if ($wbl -match 'mesh ok') { return @('setup', 'Fluent setup') }
    if ($wbl -match 'geometry ok') { return @('mesh', 'Meshing') }
    if ($wbl -match 'ERROR') { return @('error', 'see wb.log') }
    return @('geometry', 'SpaceClaim')
}

try {
    $wb = Join-Path $env:CAE_ANSYS_ROOT 'Framework\bin\Win64\RunWB2.exe'
    if (-not (Test-Path $wb)) { throw "RunWB2.exe not found: $wb" }
    # Meshing (Mechanical) closes at start when its language is Korean (docs/LESSONS.md): use en-us, keep a backup.
    # A missing file means Mechanical follows the Windows language, so it is written as well.
    $ls = Join-Path $env:APPDATA "Ansys\v$($env:CAE_ANSYS_CODE)\languagesettings.txt"
    $lt = if (Test-Path $ls) { (Get-Content $ls -Raw).Trim() } else { '(none)' }
    if ($lt -notmatch 'lang=en') {
        if (Test-Path $ls) { Copy-Item $ls "$ls.bak_$(Get-Date -Format yyyyMMdd)" -Force }
        Write-Utf8File $ls 'lang=en-us'
        Write-Log "Mechanical language was '$lt', set to lang=en-us ($ls)"
    } else { Write-Log "Mechanical language: $lt" }
    if (Test-Path $case) { Remove-Item -Recurse -Force $case }
    New-Item -ItemType Directory -Force $case | Out-Null
    Write-JsonFile "$case\params.json" $pr
    Set-Content -Path "$case\scripts.txt" -Value $PSScriptRoot -Encoding ascii
    Set-Content -Path 'C:\cfdwork\tmp\wp1_case.txt' -Value $case -Encoding ascii   # read by the journals and scripts
    $limit = [int]$job.needs.timeout_minutes - 10
    if ($limit -lt 20) { $limit = 20 }
    Write-Log "RunWB2 ($env:CAE_ANSYS_NAME): edge $($pr.edge), T $($pr.T_C) C, limit $limit min"
    $t0 = Get-Date; $script:JobStart = $t0
    Send-Progress 'start' "RunWB2 $env:CAE_ANSYS_NAME" -Force
    $p = Start-Process -FilePath $wb -ArgumentList '-B', '-R', "`"$PSScriptRoot\wp1_wb.wbjn`"" -WorkingDirectory $case -PassThru
    while (-not $p.WaitForExit(30000)) {
        $st = Get-Stage
        Send-Progress $st[0] $st[1]
        if (((Get-Date) - $t0).TotalMinutes -gt $limit) {
            $notes += "시간 초과 ($limit 분): Workbench 강제 종료"; Write-Log 'timeout'; break
        }
    }
    Stop-AnsysProcesses -Since $t0 | Out-Null
    Write-Log ("Workbench finished in {0:N1} min" -f ((Get-Date) - $t0).TotalMinutes)

    foreach ($f in 'wb.log', 'sc_geometry.log', 'wb_mesh.log', 'mesh_info.json', 'fl_setup.log', 'fl_solve.log', 'iterations.csv',
                   'residuals.csv', 'axis.csv', 'walls.csv', 'outlet.csv', 'dp_history.out', 'result_fluent.json',
                   'fluent_transcript.trn') {
        if (Test-Path "$case\$f") { Copy-Item "$case\$f" $OutDir -Force }
    }
    if (Test-Path "$case\img") { Copy-Item "$case\img" (Join-Path $OutDir 'img') -Recurse -Force }   # Fluent pictures (+ mesh pictures if keep_images)
    $mi = Read-JsonFile "$case\mesh_info.json"
    $r = Read-JsonFile "$case\result_fluent.json"
    if (-not $mi) { throw 'no mesh (see wb.log, sc_geometry.log, wb_mesh.log)' }
    if (-not $r) { throw 'no Fluent result (see wb.log, fl_setup.log, fl_solve.log)' }
    if (-not $r.ok) { throw "Fluent run failed: $($r.error)" }
    $r | Add-Member -NotePropertyName minutes -NotePropertyValue ((Get-Date) - $t0).TotalMinutes -Force
    $imbOk = ($null -ne $r.mass_imbalance_pct) -and ([math]::Abs([double]$r.mass_imbalance_pct) -le 0.1)   # mass must balance
    if ($r.converged) { $status = 'Done' }
    elseif (-not $imbOk) { $status = 'Unconverged'; $notes += ('수렴하지 않음({0}): 질량 불균형 {1:F2} % (기준 0.1 %), 결과 사용 불가' -f $r.state, [double]$r.mass_imbalance_pct) }
    elseif ($r.dp_spread_last500_pct -lt 0.5) { $status = 'Done'; $notes += ('수렴 기준 미달({0}), 마지막 500회 dp 변동 {1:F3} % → 평균값 사용' -f $r.state, [double]$r.dp_spread_last500_pct) }
    else { $status = 'Unconverged'; $notes += ('수렴하지 않음({0}), 마지막 500회 dp 변동 {1:F2} %. 비정상 계산 필요' -f $r.state, [double]$r.dp_spread_last500_pct) }
    if ($r.outlet_reverse_flow) { $notes += '출구에 역류 있음 (u_out_min < 0)' }
} catch { $notes += "실패: $($_.Exception.Message)"; Write-Log "FAILED: $($_.Exception.Message)" }

$res = [ordered]@{ status = $status; route = 'workbench'; edge = $pr.edge; chamfer_deg = $pr.chamfer_deg; T_C = $pr.T_C; cells = $(if ($mi) { $mi.cells }); ansys = $env:CAE_ANSYS_NAME
                   wbpj = "$case\wb\wp1.wbpj"; notes = $notes }
if ($r -and $r.ok) {
    foreach ($k in 'Re_D', 'dp_tap_Pa', 'Cd', 'C', 'F_N', 'fluent_Cd', 'fluent_F_N', 'p_back_Pa', 'dp_back_Pa', 'dp_ch_Pa', 'F_ch_N', 'u_out_min',
                   'mass_imbalance_pct', 'continuity', 'Re_ori', 'state', 'dp_spread_last500_pct', 'iterations', 'minutes', 'minutes_fluent', 'exports') { $res[$k] = $r.$k }
    Write-Utf8File (Join-Path $OutDir 'summary.csv') ("edge,T_C,cells,Re_D,dp_tap_Pa,Cd,C,F_N,dp_back_Pa,dp_ch_Pa,state,iterations,minutes`r`n" +
        ('{0},{1},{2},{3:F2},{4:F2},{5:F5},{6:F5},{7:F3},{8:F2},{9:F2},{10},{11},{12:F2}' -f $pr.edge, $pr.T_C, $mi.cells, [double]$r.Re_D,
         [double]$r.dp_tap_Pa, [double]$r.Cd, [double]$r.C, [double]$r.F_N, [double]$r.dp_back_Pa, [double]$r.dp_ch_Pa, $r.state, $r.iterations,
         [double]$r.minutes) + "`r`n")
}
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]$res)
$md = @("# WP1: $($pr.edge) 입구$(if ($pr.chamfer_deg) { " (한쪽 $($pr.chamfer_deg)°)" }), $($pr.T_C) °C (Workbench)", '',
        "- 형상: 챔버 Ø40 - 통로 Ø4 - 오리피스 Ø2 × 2 - 챔버 Ø40 (docs/WP1_형상/README.md), 격자 수준 $level, 셀 $(if ($mi) { $mi.cells })",
        "- 경로: SpaceClaim → Meshing(매핑 사각형) → Fluent Setup → Solution, $($env:CAE_ANSYS_NAME)",
        "- 오일: 밀도 $($pr.rho) kg/m³, 점도 $($pr.mu) Pa·s. 유량 $($pr.Q) m³/s 고정",
        '- Cd = Q / (A_o √(2 Δp_tap / ρ)), F = Δp_tap × A_ann (A_ann = 1,135.9 mm²)',
        "- Workbench 프로젝트(작업자 노트북): $case\wb\wp1.wbpj")
if ($r -and $r.ok) { $md += ('- 결과: Δp_tap {0:F0} Pa, Cd {1:F4}, F {2:F2} N, Re_D {3:F0}, 반복 {4} ({5})' -f
                            [double]$r.dp_tap_Pa, [double]$r.Cd, [double]$r.F_N, [double]$r.Re_D, $r.iterations, $r.state)
                     $md += ('- 확인: 뒷면 평균 기준 Δp {0:F0} Pa (탭 대비 {1:F2} %), 챔버 사이 Δp {2:F0} Pa (참고), 질량 불균형 {3:F4} %' -f
                            [double]$r.dp_back_Pa, (([double]$r.dp_back_Pa / [double]$r.dp_tap_Pa - 1) * 100), [double]$r.dp_ch_Pa, [double]$r.mass_imbalance_pct) }
foreach ($n in $notes) { $md += "- $n" }
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
$fin = if ($r -and $r.ok) { 'Cd {0:F4}, F {1:F1} N, {2}' -f [double]$r.Cd, [double]$r.F_N, $r.state } else { ($notes -join '; ') }
if ($script:JobStart) { Send-Progress "finished-$status" $fin -Force }
if ($status -ne 'Done') { exit 1 }
