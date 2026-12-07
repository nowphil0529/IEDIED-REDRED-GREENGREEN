# Press OK on a modal Fluent "Error" dialog. While such a dialog is open, Fluent ignores every
# command from the scripts (they hang). Usage: powershell -File dismiss_dialog.ps1
Add-Type -AssemblyName System.Windows.Forms
$ws = New-Object -ComObject WScript.Shell
for ($i = 0; $i -lt 5; $i++) {
    if (-not $ws.AppActivate('Error')) { break }
    Start-Sleep -Milliseconds 400
    [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
    Start-Sleep -Milliseconds 800
    Write-Output "closed an Error dialog"
}
