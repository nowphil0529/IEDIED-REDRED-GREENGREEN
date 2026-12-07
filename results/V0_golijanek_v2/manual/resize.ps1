# Resize every PNG in manual\shots to max 1700 px wide JPEG (quality 82) in manual\site\img. Optional crop: name=x,y,w,h in $Crops.
param([string]$Only = '')
Add-Type -AssemblyName System.Drawing
$src = 'C:\cfdwork\ied_v2\manual\shots'
$dst = 'C:\cfdwork\ied_v2\manual\site\img'
New-Item -ItemType Directory -Force $dst | Out-Null
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$ep = New-Object System.Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality, [long]82)
foreach ($f in Get-ChildItem $src -Filter *.png) {
  if ($f.BaseName -eq 'tmp') { continue }
  if ($Only -and $f.BaseName -notlike $Only) { continue }
  $img = [System.Drawing.Image]::FromFile($f.FullName)
  # drop the Windows taskbar (bottom 80 px at 2560x1440)
  $srcH = $img.Height; $srcW = $img.Width; if ($img.Height -eq 1440) { $srcH = 1358 }
  $probe = New-Object System.Drawing.Bitmap $img; if ($probe.Width -eq 2560 -and $probe.GetPixel(2100, 600).A -eq 0) { $srcW = 1918; $srcH = 1005 }; $probe.Dispose()
  $outW = [Math]::Min(1700, $srcW); $outH = [int]($srcH * $outW / $srcW)
  $bmp = New-Object System.Drawing.Bitmap $outW, $outH
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $src0 = New-Object System.Drawing.Bitmap $img; $crop = $src0.Clone((New-Object System.Drawing.Rectangle 0, 0, $srcW, $srcH), $src0.PixelFormat); $src0.Dispose(); $crop.SetResolution(96, 96); $g.DrawImage($crop, 0, 0, $outW, $outH); $crop.Dispose()
  $g.Dispose(); $img.Dispose()
  $bmp.Save("$dst\$($f.BaseName).jpg", $enc, $ep); $bmp.Dispose()
}
Get-ChildItem $dst | Measure-Object Length -Sum | ForEach-Object { "files $($_.Count) bytes $($_.Sum)" }




