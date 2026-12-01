# Sales Engineering Insights - creates the desktop shortcut for the app (Windows)
# Usage: right-click this file > Run with PowerShell
#    or: powershell -ExecutionPolicy Bypass -File create_desktop_shortcut_windows.ps1
$ErrorActionPreference = 'Continue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$py   = $null
foreach ($c in @('pythonw.exe','python.exe')) {
  $p = (Get-Command $c -ErrorAction SilentlyContinue).Source
  if ($p) { $py = $p; break }
}
if (-not $py) {
  $launcher = (Get-Command py -ErrorAction SilentlyContinue).Source
  if ($launcher) { $py = $launcher }
}
if (-not $py) { Write-Host '  ERROR Python not found on PATH. Install Python 3 and run this again.' -ForegroundColor Red; Read-Host 'Press Enter to close'; exit 1 }

$script = Join-Path $here 'sei_desktop.py'
if (-not (Test-Path $script)) { Write-Host '  ERROR sei_desktop.py is not in this folder.' -ForegroundColor Red; Read-Host 'Press Enter to close'; exit 1 }

# name taken from the edition found in this folder
$name = 'Sales Engineering Insights'
$desktop = [Environment]::GetFolderPath('Desktop')
$lnkPath = Join-Path $desktop ($name + '.lnk')

$ws = New-Object -ComObject WScript.Shell
$lnk = $ws.CreateShortcut($lnkPath)
$lnk.TargetPath = $py
if ($py -like '*\py.exe') { $lnk.Arguments = '-3 "' + $script + '"' } else { $lnk.Arguments = '"' + $script + '"' }
$lnk.WorkingDirectory = $here
$lnk.Description = 'Opens the dashboard in its own window and refreshes the data'
$ico = Join-Path $here 'icon.ico'
if (Test-Path $ico) { $lnk.IconLocation = $ico }
$lnk.Save()

Write-Host ''
Write-Host ("  OK  Shortcut created: " + $lnkPath) -ForegroundColor Green
if ($py -like '*pythonw*') {
  Write-Host '      Opens with no console window. To watch the refresh progress, use SEI_Desktop.bat.'
} else {
  Write-Host '      A console window opens alongside; that is where the refresh progress is shown.'
}
Write-Host ''
Read-Host 'Press Enter to close'
