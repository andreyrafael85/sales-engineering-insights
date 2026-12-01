# Sales Engineering Insights - setup on Windows
# Checks/installs Python 3 and the Salesforce CLI, then signs you in to Salesforce.
$ErrorActionPreference = 'Continue'
$Instance = '$INSTANCE'
$Alias = if ($env:SEI_ALIAS) { $env:SEI_ALIAS } else { 'minhaorg' }

# URL da org vem do config.json (copie o config.example.json e edite)
$cfgPath = Join-Path $PSScriptRoot 'config.json'
$Instance = ''
if (Test-Path $cfgPath) { try { $Instance = (Get-Content $cfgPath -Raw | ConvertFrom-Json).instanceUrl } catch {} }
if (-not $Instance -or $Instance -like '*SUA-ORG*') { Write-Host '  ERROR Crie o config.json a partir do config.example.json com a URL da sua org.' -ForegroundColor Red; exit 1 }

function Ok($m)   { Write-Host "  OK    $m" -ForegroundColor Green }
function Info($m) { Write-Host "  ...   $m" }
function Fail($m) { Write-Host "  ERROR $m" -ForegroundColor Red; exit 1 }
function Refresh-Path { $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') }
function Has-Python {
  foreach ($c in @(@('py','-3'), @('python'))) {
    try { $exe = $c[0]; $a = @($c | Select-Object -Skip 1) + @('-c','import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)')
          & $exe @a 2>$null; if ($LASTEXITCODE -eq 0) { return $true } } catch {}
  }
  return $false
}
Write-Host ''
Write-Host 'Sales Engineering Insights - Windows setup'
Write-Host ''

# 1) Python
if (Has-Python) { Ok 'Python 3 found' }
else {
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    Info 'Installing Python 3.12 with winget (current user only)...'
    winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
    Refresh-Path
  }
  if (-not (Has-Python)) {
    Start-Process 'https://www.python.org/downloads/windows/'
    Fail 'Install Python 3 (tick "Add Python to PATH"), close this window and run the setup again.'
  }
  Ok 'Python 3 installed'
}

# 2) Salesforce CLI
if (Get-Command sf -ErrorAction SilentlyContinue) { Ok ("Salesforce CLI found: " + ((sf --version) | Select-Object -First 1)) }
else {
  $url = 'https://developer.salesforce.com/media/salesforce-cli/sf/channels/stable/sf-x64.exe'
  $exe = Join-Path $env:TEMP 'sf-x64.exe'
  Info 'Downloading the official Salesforce CLI installer...'
  try { Invoke-WebRequest -Uri $url -OutFile $exe -UseBasicParsing } catch { Start-Process 'https://developer.salesforce.com/tools/salesforcecli'; Fail "Could not download $url (proxy?). Install it from the page that just opened and run the setup again." }
  Info 'Opening the installer: follow the screens to finish the installation.'
  Start-Process -FilePath $exe -Wait
  Refresh-Path
  if (-not (Get-Command sf -ErrorAction SilentlyContinue)) { Fail 'The sf command is not available yet. Close this window, open a new one and run the setup again.' }
  Ok 'Salesforce CLI installed'
}

# 3) Sign-in
$logged = $false
try { $j = sf org display --target-org $Alias --json 2>$null | Out-String | ConvertFrom-Json; if ($j.status -eq 0) { $logged = $true; Ok ("Already signed in: " + $j.result.username) } } catch {}
if (-not $logged) {
  Info 'Opening the browser for Salesforce SSO sign-in...'
  sf org login web --alias $Alias --instance-url $Instance
  if ($LASTEXITCODE -ne 0) { Fail 'Sign-in was not completed. If the "Salesforce CLI" app is blocked, ask your Salesforce admin to allow it.' }
  Ok 'Signed in'
}
Write-Host ''
Ok 'All set. To load your data, double-click SEI_Desktop.bat'
