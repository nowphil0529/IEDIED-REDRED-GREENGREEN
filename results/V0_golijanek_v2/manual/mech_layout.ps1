# Widen the Outline/Details panes of the Meshing (Mechanical) window by dragging the splitters.
. C:\cfdwork\ied_v2\manual\ui.ps1
$p = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -match 'Meshing|Mechanical' } | Select-Object -First 1
if (-not $p) { "no meshing window"; return }
Set-Target $p.Id; Front; Start-Sleep 1
function Drag([int]$x1, [int]$y1, [int]$x2, [int]$y2) {
  [U32]::SetCursorPos($x1, $y1); Start-Sleep -Milliseconds 300
  [U32]::mouse_event(0x02, 0, 0, 0, [IntPtr]::Zero); Start-Sleep -Milliseconds 300
  for ($k = 1; $k -le 20; $k++) { [U32]::SetCursorPos([int]($x1 + ($x2 - $x1) * $k / 20), [int]($y1 + ($y2 - $y1) * $k / 20)); Start-Sleep -Milliseconds 30 }
  Start-Sleep -Milliseconds 300
  [U32]::mouse_event(0x04, 0, 0, 0, [IntPtr]::Zero); Start-Sleep -Milliseconds 800
}
Drag 384 800 960 800      # vertical splitter: left panes | graphics
Drag 200 884 200 600      # horizontal splitter: Outline / Details
Shot 'layout_check' | Out-Null
"layout done"
