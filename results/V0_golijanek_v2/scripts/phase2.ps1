# Wait for the main batch, then run phase 2 in one Fluent GUI session (screenshots continue), then CFD-Post.
$W = 'C:\cfdwork\ied_v2'
$py = "$HOME\AppData\Local\Programs\Python\Python314\python.exe"
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
while (-not (Test-Path "$W\logs\fl_run_cases.done")) { Start-Sleep 30 }
Start-Sleep 20
Get-Process | Where-Object { $_.ProcessName -match '^fluent|^cx' } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep 5
# post-export list = all main cases
& $py -c "import json; ids=[json.loads(l)['id'] for l in open(r'$W\05_solve\summary.jsonl') if l.strip()]; json.dump(ids, open(r'$W\05_solve\post_list.json','w'))"
# phase-2 jobs
& $py -c @"
import json
rows = {r['id']: r for r in json.load(open(r'$W\05_solve\dp_table.json'))}
jobs = []
for cid, tag in (('S1_9', 'medium_long50D'), ('S3_4', 'coarse'), ('S1_9', 'coarse'), ('S3_4', 'fine'), ('S1_9', 'fine')):
    jobs.append(dict(rows[cid], id='%s_%s' % (cid, tag), base='C:/cfdwork/ied_v2/05_solve/base_%s.cas.h5' % tag, mesh=tag, iters=7000))
json.dump(jobs, open(r'$W\05_solve\jobs.json', 'w'), indent=1)
json.dump(dict(id='S1_9', dt=0.002, steps=1000, iters_per_step=15), open(r'$W\05_solve\transient.json', 'w'))
"@
Remove-Item "$W\logs\fl_run_cases.done", "$W\logs\fl_post_export.done", "$W\logs\fl_transient.done" -ErrorAction SilentlyContinue
$jou = @"
/file/start-transcript "C:/cfdwork/ied_v2/logs/phase2.trn"
/file/read-journal "C:/cfdwork/ied_v2/scripts/fl_post_export.py"

/file/read-journal "C:/cfdwork/ied_v2/scripts/fl_make_base.py"

/file/read-journal "C:/cfdwork/ied_v2/scripts/fl_run_cases.py"

/file/read-journal "C:/cfdwork/ied_v2/scripts/fl_transient.py"

/exit yes
"@
Set-Content "$W\scripts\phase2.jou" $jou -Encoding ascii
$fl = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'
$p = Start-Process -FilePath $fl -ArgumentList '2ddp', '-t4', '-wait', '-i', "$W\scripts\phase2.jou" -WorkingDirectory $W -PassThru
New-Item -ItemType Directory -Force "$W\shots\phase2" | Out-Null
$k = 0
while (-not (Test-Path "$W\logs\fl_transient.done")) {
    Start-Sleep 150; $k++
    $win = Get-Process | Where-Object { $_.MainWindowTitle -match 'Fluent' -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1
    if ($win) { & powershell -ExecutionPolicy Bypass -File "$W\scripts\capture.ps1" -ProcId $win.Id -Out ("$W\shots\phase2\p2_{0:D3}.png" -f $k) -Maximize | Out-Null }
    if ($p.HasExited) { break }
}
Start-Sleep 30
Get-Process | Where-Object { $_.ProcessName -match '^fluent|^cx' } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep 5
foreach ($c in 'S3_4', 'S1_9', 'S4_1') { & powershell -ExecutionPolicy Bypass -File "$W\scripts\post3d.ps1" -Case $c | Out-Null }
"phase2 finished" | Set-Content "$W\logs\phase2.done"
