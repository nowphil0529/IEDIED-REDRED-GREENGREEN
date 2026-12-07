param([string]$Case = 'S3_4')
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
$W = 'C:\cfdwork\ied_v2'
New-Item -ItemType Directory -Force "$W\06_results\post3d" | Out-Null
$t = Get-Content "$W\scripts\post3d.cse" -Raw
$t = $t.Replace('CASEFILE', "C:/cfdwork/ied_v2/05_solve/$Case.cas.h5").Replace('OUTDIR', 'C:/cfdwork/ied_v2/06_results/post3d').Replace('TAG', $Case)
Set-Content "$W\scripts\post3d_$Case.cse" $t -Encoding ascii
$cp = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\CFD-Post\bin\cfdpost.exe'
$p = Start-Process -FilePath $cp -ArgumentList '-batch', "$W\scripts\post3d_$Case.cse" -WorkingDirectory $W -PassThru -RedirectStandardOutput "$W\logs\post3d_$Case.out" -RedirectStandardError "$W\logs\post3d_$Case.err"
if (-not $p.WaitForExit(900000)) { $p | Stop-Process -Force; 'TIMEOUT' }
Get-Content "$W\logs\post3d_$Case.out" -Tail 15
Get-Content "$W\logs\post3d_$Case.err" -Tail 10
Get-ChildItem "$W\06_results\post3d" -Filter "$Case*" | Select-Object Name, Length
