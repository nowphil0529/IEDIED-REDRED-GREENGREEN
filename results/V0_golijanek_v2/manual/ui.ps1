# UI helper for Fluent/Ansys GUI tours: find tree items via UI Automation, double-click, capture screen.
# Usage (dot-source):  . C:\cfdwork\ied_v2\manual\ui.ps1 ; Set-Target 67340 ; Open-Item 'Viscous' ; Shot 'x'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Drawing, System.Windows.Forms
if (-not ([System.Management.Automation.PSTypeName]'U32').Type) {
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class U32 {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, IntPtr e);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  public static uint FgPid() { uint p; GetWindowThreadProcessId(GetForegroundWindow(), out p); return p; }
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, IntPtr e);
  public static void Click(int x, int y, int n, bool right) {
    SetCursorPos(x, y);
    for (int i = 0; i < n; i++) {
      if (right) { mouse_event(0x08,0,0,0,IntPtr.Zero); mouse_event(0x10,0,0,0,IntPtr.Zero); }
      else { mouse_event(0x02,0,0,0,IntPtr.Zero); mouse_event(0x04,0,0,0,IntPtr.Zero); }
      System.Threading.Thread.Sleep(60);
    }
  }
}
"@
}
[U32]::SetProcessDPIAware() | Out-Null
$AE = [System.Windows.Automation.AutomationElement]
$TS = [System.Windows.Automation.TreeScope]

function Set-Target([int]$ProcId) {
  $script:Proc = Get-Process -Id $ProcId
  $script:Root = $AE::FromHandle($script:Proc.MainWindowHandle)
}
function Front { if ([U32]::FgPid() -ne $script:Proc.Id) { [U32]::keybd_event(0x12,0,0,[IntPtr]::Zero); [U32]::keybd_event(0x12,0,2,[IntPtr]::Zero); Start-Sleep -Milliseconds 200; [U32]::SetForegroundWindow($script:Proc.MainWindowHandle) | Out-Null; Start-Sleep -Milliseconds 300; [U32]::keybd_event(0x1B,0,0,[IntPtr]::Zero); [U32]::keybd_event(0x1B,0,2,[IntPtr]::Zero) }; [U32]::ShowWindow($script:Proc.MainWindowHandle, 3) | Out-Null; [U32]::SetForegroundWindow($script:Proc.MainWindowHandle) | Out-Null; Start-Sleep -Milliseconds 400 }

function Find-Tree([string]$Name, [string]$Like = '') {
  $c = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [System.Windows.Automation.ControlType]::TreeItem)
  $all = $script:Root.FindAll($TS::Descendants, $c)
  foreach ($i in $all) {
    $n = $i.Current.Name
    if ($Like) { if ($n -like $Like) { return $i } }
    elseif ($n -eq $Name) { return $i }
  }
  return $null
}
function Expand([string]$Name) {
  $i = Find-Tree $Name
  if (-not $i) { return "no $Name" }
  try { $i.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand() } catch {}
  Start-Sleep -Milliseconds 500
  "expanded $Name"
}
function Click-El($el, [int]$n = 1, [switch]$Right) {
  if ([U32]::FgPid() -ne $script:Proc.Id) { Front; if ([U32]::FgPid() -ne $script:Proc.Id) { throw "Fluent not in front - abort click" } }
  $r = $el.Current.BoundingRectangle
  $x = [int]($r.X + [Math]::Min(40, $r.Width / 2)); $y = [int]($r.Y + $r.Height / 2)
  [U32]::Click($x, $y, $n, [bool]$Right)
}
function Open-Item([string]$Name, [string]$Like = '') {
  Front
  $i = Find-Tree $Name $Like
  if (-not $i) { return "NOT FOUND $Name $Like" }
  try { $i.GetCurrentPattern([System.Windows.Automation.ScrollItemPattern]::Pattern).ScrollIntoView() } catch {}
  Start-Sleep -Milliseconds 300
  Click-El $i 2
  Start-Sleep -Seconds 3
  "opened $($i.Current.Name)"
}
function Shot([string]$Name) {
  Front
  $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($b.X, $b.Y, 0, 0, $bmp.Size)
  $g.Dispose()
  $out = "C:\cfdwork\ied_v2\manual\shots\$Name.png"
  $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
  "saved $out"
}
function Windows-Of {
  # top-level windows belonging to the process (dialogs)
  $c = New-Object System.Windows.Automation.PropertyCondition($AE::ProcessIdProperty, $script:Proc.Id)
  $AE::RootElement.FindAll($TS::Children, $c) | ForEach-Object { $_.Current.Name }
}
function Close-Dialog([string]$Title) {
  $c = New-Object System.Windows.Automation.PropertyCondition($AE::ProcessIdProperty, $script:Proc.Id)
  foreach ($w in $AE::RootElement.FindAll($TS::Children, $c)) {
    if ($w.Current.Name -like $Title) {
      $bc = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
      foreach ($b in $w.FindAll($TS::Descendants, $bc)) {
        if ($b.Current.Name -match '^(Cancel|Close)$') { try { $b.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke() } catch { Click-El $b }; return "closed $($w.Current.Name)" }
      }
      try { $w.GetCurrentPattern([System.Windows.Automation.WindowPattern]::Pattern).Close(); return "wclosed" } catch {}
    }
  }
  "no dialog $Title"
}

function Cancel {
  $bc = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [System.Windows.Automation.ControlType]::Button)
  $best = $null; $by = -1
  foreach ($b in $script:Root.FindAll($TS::Descendants, $bc)) {
    if ($b.Current.Name -match '^(Cancel|Close)$' -and -not $b.Current.IsOffscreen) {
      $y = $b.Current.BoundingRectangle.Y
      if ($b.Current.Name -eq 'Cancel') { $y += 100000 }
      if ($y -gt $by -and $b.Current.BoundingRectangle.Y -gt 500 -and $b.Current.BoundingRectangle.Width -gt 60) { $best = $b; $by = $y }
    }
  }
  if ($best) { Click-El $best; Start-Sleep 1; return "clicked $($best.Current.Name)" }
  "no cancel"
}
function Sub([string]$Parent) { Expand $Parent | Out-Null
  $c = New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, [System.Windows.Automation.ControlType]::TreeItem)
  $script:Root.FindAll($TS::Descendants,$c) | % { $_.Current.Name } }

function Collapse([string]$Name) { $i = Find-Tree $Name; if ($i) { try { $i.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Collapse() } catch {} }; Start-Sleep -Milliseconds 400 }

function Toggle([string]$Name) { Front; if ([U32]::FgPid() -ne $script:Proc.Id) { throw "not front" }; $i = Find-Tree $Name; if (-not $i) { return "no $Name" }; $r = $i.Current.BoundingRectangle; [U32]::Click([int]($r.X - 20), [int]($r.Y + $r.Height/2), 1, $false); Start-Sleep -Milliseconds 700; "toggled $Name" }





function Click-Name([string]$Name, [string]$Type = 'ListItem', [int]$n = 1) {
  $ct = [System.Windows.Automation.ControlType]::$Type
  $c = New-Object System.Windows.Automation.AndCondition((New-Object System.Windows.Automation.PropertyCondition($AE::ControlTypeProperty, $ct)), (New-Object System.Windows.Automation.PropertyCondition($AE::NameProperty, $Name)))
  $e = $script:Root.FindFirst($TS::Descendants, $c)
  if (-not $e) { return "no $Type $Name" }
  Click-El $e $n; Start-Sleep 2; "clicked $Name"
}


function Wheel([int]$x, [int]$y, [int]$notches) { Front; [U32]::SetCursorPos($x, $y); for ($k=0; $k -lt [Math]::Abs($notches); $k++) { [U32]::mouse_event(0x0800,0,0,$(if ($notches -gt 0) { [uint32]4294967176 } else { [uint32]120 }),[IntPtr]::Zero); Start-Sleep -Milliseconds 120 }; Start-Sleep -Milliseconds 500 }


