# Run fl_run_cases.py in a Fluent GUI session and capture the Fluent window every $Every seconds.
param([int]$Every = 90)
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
$W = 'C:\cfdwork\ied_v2'
Remove-Item "$W\logs\run_cases.trn", "$W\logs\fl_run_cases.done" -ErrorAction SilentlyContinue
$fl = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'
$p = Start-Process -FilePath $fl -ArgumentList '2ddp', '-t4', '-wait', '-i', "$W\scripts\run_cases.jou" -WorkingDirectory $W -PassThru
New-Item -ItemType Directory -Force "$W\shots\run" | Out-Null
$k = 0
while (-not (Test-Path "$W\logs\fl_run_cases.done")) {
    Start-Sleep $Every
    $k++
    $win = Get-Process | Where-Object { $_.MainWindowTitle -match 'Fluent' -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1
    if ($win) {
        $last = (Get-Content "$W\logs\fl_run_cases.log" -ErrorAction SilentlyContinue | Select-Object -Last 1) -replace '[^A-Za-z0-9_]', '_'
        & powershell -ExecutionPolicy Bypass -File "$W\scripts\capture.ps1" -ProcId $win.Id -Out ("$W\shots\run\run_{0:D3}.png" -f $k) | Out-Null
    }
    if ($p.HasExited) { break }
}
"finished; shots=$k"
Get-Content "$W\logs\fl_run_cases.log"
