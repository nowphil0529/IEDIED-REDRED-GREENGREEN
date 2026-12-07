# After phase 2: export the full field of the 50D-downstream case (batch Fluent, no GUI).
$W = 'C:\cfdwork\ied_v2'
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
while (-not (Test-Path "$W\logs\phase2.done")) { Start-Sleep 30 }
Get-Process | Where-Object { $_.ProcessName -match '^fluent|^cx' } | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep 5
'["S1_9_medium_long50D"]' | Set-Content "$W\05_solve\post_list.json" -Encoding ascii
Remove-Item "$W\logs\fl_post_export.done" -ErrorAction SilentlyContinue
Set-Content "$W\scripts\phase3.jou" "/file/read-journal `"C:/cfdwork/ied_v2/scripts/fl_post_export.py`"`n`n/exit yes`n" -Encoding ascii
$fl = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\fluent\ntbin\win64\fluent.exe'
$p = Start-Process -FilePath $fl -ArgumentList '2ddp', '-g', '-t4', '-wait', '-i', "$W\scripts\phase3.jou" -WorkingDirectory $W -PassThru
$t = 0
while (-not (Test-Path "$W\logs\fl_post_export.done") -and $t -lt 900) { Start-Sleep 10; $t += 10 }
Start-Sleep 10
Get-Process | Where-Object { $_.ProcessName -match '^fluent|^cx' } | Stop-Process -Force -ErrorAction SilentlyContinue
'phase3 done' | Set-Content "$W\logs\phase3.done"
