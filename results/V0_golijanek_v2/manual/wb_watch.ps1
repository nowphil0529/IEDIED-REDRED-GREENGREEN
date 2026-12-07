# Launch Workbench GUI with the tour journal and capture the screen at every "step NAME" in the log.
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
. C:\cfdwork\ied_v2\manual\ui.ps1
$LOG = 'C:\cfdwork\ied_v2\logs\wb_manual_tour.log'
Remove-Item $LOG -ErrorAction SilentlyContinue
$wb = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe'
Start-Process -FilePath $wb -ArgumentList '-I', '-R', 'C:\cfdwork\ied_v2\manual\wb_tour.wbjn' | Out-Null
$done = @{}
$t0 = Get-Date
while (((Get-Date) - $t0).TotalMinutes -lt 25) {
    Start-Sleep 2
    if (-not (Test-Path $LOG)) { continue }
    $lines = Get-Content $LOG
    if (($lines -contains 'layout') -and -not $done.ContainsKey('__layout')) { $done['__layout'] = 1; Start-Sleep 3; & C:\cfdwork\ied_v2\manual\mech_layout.ps1 }
    foreach ($l in $lines) {
        if ($l -match '^step (\S+)$' -and -not $done.ContainsKey($Matches[1])) {
            $name = $Matches[1]; $done[$name] = 1
            Start-Sleep 15
            $pat = if ($name -like 'w*') { 'Workbench' } else { 'Meshing|Mechanical' }
            $p = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -match $pat } | Select-Object -First 1
            if ($p) { Set-Target $p.Id; Front; Start-Sleep 1 }
            Shot $name | Out-Null
            "shot $name ($($p.MainWindowTitle))"
        }
    }
    if ($lines -match 'tour done|ERROR') { break }
}
Get-Content $LOG

