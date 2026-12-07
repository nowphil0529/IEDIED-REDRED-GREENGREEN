# Capture one application window to PNG (works even if the window is behind others).
# Usage: capture.ps1 -Match "SpaceClaim" -Out C:\cfdwork\ied_v2\shots\x.png [-Maximize]
param([string]$Match, [string]$Out, [switch]$Maximize, [int]$ProcId = 0)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W32 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[W32]::SetProcessDPIAware() | Out-Null
if ($ProcId -gt 0) { $p = Get-Process -Id $ProcId -ErrorAction SilentlyContinue }
else { $p = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and ($_.MainWindowTitle -match $Match -or $_.ProcessName -match $Match) } | Select-Object -First 1 }
if (-not $p) { Write-Output "NO WINDOW for '$Match'"; exit 1 }
$h = $p.MainWindowHandle
if ($Maximize) { [W32]::ShowWindow($h, 3) | Out-Null; Start-Sleep -Milliseconds 1500 }
$r = New-Object W32+RECT
[W32]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.R - $r.L; $hh = $r.B - $r.T
$bmp = New-Object System.Drawing.Bitmap $w, $hh
$g = [System.Drawing.Graphics]::FromImage($bmp)
$dc = $g.GetHdc()
[W32]::PrintWindow($h, $dc, 2) | Out-Null     # 2 = PW_RENDERFULLCONTENT (DirectX/OpenGL content)
$g.ReleaseHdc($dc); $g.Dispose()
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
Write-Output ("saved {0} ({1}x{2}) from '{3}'" -f $Out, $w, $hh, $p.MainWindowTitle)

