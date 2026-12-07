# Who runs what, right now: reads the queue branch (and finished results on main) and prints a short summary.
#   powershell -ExecutionPolicy Bypass -File C:\cfdwork\ied-worker\repo\system\status.ps1
#   ... -Filter D        only job ids starting with D
param([string]$Filter = '')
. "$PSScriptRoot\common.ps1"
$P = Get-WorkerPaths
$q = $P.Queue
if (-not (Test-Path (Join-Path $q '.git'))) { Write-Host 'no queue clone: run setup_check.ps1 first'; exit 1 }
Invoke-Git $q @('fetch', '-q', 'origin', 'queue') | Out-Null
Invoke-Git $q @('reset', '-q', '--hard', 'origin/queue') | Out-Null
Invoke-Git $P.Repo @('fetch', '-q', 'origin', 'main') | Out-Null
$now = (Get-Date).ToUniversalTime()

function Get-Jobs([string]$state) {
    @(Get-ChildItem (Join-Path $q "jobs\$state") -Filter *.json -ErrorAction SilentlyContinue |
        ForEach-Object { Read-JsonFile $_.FullName } | Where-Object { $_.id -like "$Filter*" })
}
$st = [ordered]@{}
foreach ($s in 'queue', 'running', 'review', 'done', 'failed') { $st[$s] = @(Get-Jobs $s) }   # @(): one job would unroll to a single object (no .Count, PS 5.1)
Write-Host ("{0:yyyy-MM-dd HH:mm}  queue {1}, running {2}, review {3}, done {4}, failed {5}" -f (Get-Date),
    $st.queue.Count, $st.running.Count, $st.review.Count, $st.done.Count, $st.failed.Count)

Write-Host "`n[running]"
foreach ($j in ($st.running | Sort-Object { $_.claim.worker })) {
    $min = [math]::Round(($now - (ConvertFrom-Iso $j.claim.started)).TotalMinutes)
    $hb = [math]::Round(($now - (ConvertFrom-Iso $j.claim.heartbeat)).TotalMinutes)
    Write-Host ("  {0,-16} {1,-26} {2,4} min  (est {3} min, heartbeat {4} min ago){5}" -f $j.claim.worker, $j.id, $min,
        $j.needs.est_minutes, $hb, $(if ($hb -gt 20) { '  <- no heartbeat for a while' } else { '' }))
}
Write-Host "`n[workers]"
foreach ($w in @(Get-ChildItem (Join-Path $q 'workers') -Filter *.json | ForEach-Object { Read-JsonFile $_.FullName })) {
    $seen = [math]::Round(($now - (ConvertFrom-Iso $w.last_seen)).TotalMinutes)
    Write-Host ("  {0,-16} {1,-8} {2,-8} last seen {3} min ago  {4}" -f $w.name, ($w.ansys -join ','), $w.state, $seen, $w.job)
}
foreach ($s in 'review', 'done') {
    if (-not $st[$s].Count) { continue }
    Write-Host "`n[$s]"
    foreach ($j in ($st[$s] | Sort-Object id)) {
        $r = Invoke-Git $P.Repo @('show', "origin/main:results/$($j.id)/result.json")
        $line = ''
        if ($r.Code -eq 0) {
            $x = ($r.Out -join "`n") | ConvertFrom-Json
            # job field "summary_keys": which result.json values to show; else the first 4 numbers
            $keys = @(Get-Prop $j 'summary_keys' @())
            if (-not $keys.Count) {
                $keys = @($x.PSObject.Properties | Where-Object { $_.Value -is [double] -or $_.Value -is [int] -or $_.Value -is [long] -or $_.Value -is [decimal] } |
                    Select-Object -First 4 | ForEach-Object Name)
            }
            $line = ($keys | ForEach-Object { $v = $x.$_; if ($v -is [double]) { $v = '{0:G5}' -f $v }; "$_ $v" }) -join ', '
        }
        $by = @($j.attempts | Where-Object { $_.result -eq 'passed' } | Select-Object -Last 1).worker
        Write-Host ("  {0,-26} {1,-16} {2}" -f $j.id, $by, $line)
    }
}
if ($st.failed.Count) {
    Write-Host "`n[failed - needs a person]"
    foreach ($j in $st.failed) { Write-Host ("  {0,-26} {1}" -f $j.id, @($j.attempts)[-1].error) }
}
$paused = @(Get-ChildItem (Join-Path $q 'jobs\groups') -Filter *.json -ErrorAction SilentlyContinue |
    ForEach-Object { Read-JsonFile $_.FullName } | Where-Object { $_.paused })
if ($paused.Count) { Write-Host "`n[paused groups] $(($paused | ForEach-Object { $_.name }) -join ', ')" }
