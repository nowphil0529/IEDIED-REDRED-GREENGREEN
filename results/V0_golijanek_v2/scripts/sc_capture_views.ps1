# For each request "<shotname>=<doc>|<view>|<groups>": start SpaceClaim GUI with sc_shot.py, wait for
# "ready", capture the window to shots\sc_<shotname>.png, close SpaceClaim.
param([string]$Requests)
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
$W = 'C:\cfdwork\ied_v2'
$sc = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\scdm\SpaceClaim.exe'
foreach ($req in ($Requests -split ';')) {
    $name, $spec = $req -split '=', 2
    Set-Content "$W\logs\sc_view_req.txt" $spec -Encoding ascii
    $before = if (Test-Path "$W\logs\sc_shot.log") { (Get-Content "$W\logs\sc_shot.log").Count } else { 0 }
    $p = Start-Process -FilePath $sc -ArgumentList "/RunScript=`"$W\scripts\sc_shot.py`"", '/Splash=False', '/Welcome=False' -PassThru
    $t = 0
    while ($t -lt 180) {
        Start-Sleep 3; $t += 3
        if (Test-Path "$W\logs\sc_shot.log") {
            $new = Get-Content "$W\logs\sc_shot.log" | Select-Object -Skip $before
            if ($new -match 'ready|ERROR') { break }
        }
    }
    Start-Sleep 6
    & powershell -ExecutionPolicy Bypass -File "$W\scripts\capture.ps1" -ProcId $p.Id -Out "$W\shots\sc_$name.png" -Maximize | Out-Null
    Start-Sleep 2
    & powershell -ExecutionPolicy Bypass -File "$W\scripts\capture.ps1" -ProcId $p.Id -Out "$W\shots\sc_$name.png"
    $p | Stop-Process -Force
    Start-Sleep 3
}
Get-Content "$W\logs\sc_shot.log" | Select-Object -Last 12
