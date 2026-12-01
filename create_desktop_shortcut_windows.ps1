# Sales Engineering Insights - cria o atalho do app na Area de Trabalho (Windows)
# Uso: botao direito neste arquivo > Executar com o PowerShell
#   ou: powershell -ExecutionPolicy Bypass -File criar_atalho_windows.ps1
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
if (-not $py) { Write-Host '  ERRO Python nao encontrado no PATH. Instale o Python 3 e rode de novo.' -ForegroundColor Red; Read-Host 'Enter para sair'; exit 1 }

$script = Join-Path $here 'sei_desktop.py'
if (-not (Test-Path $script)) { Write-Host '  ERRO sei_desktop.py nao esta nesta pasta.' -ForegroundColor Red; Read-Host 'Enter para sair'; exit 1 }

# nome conforme a edicao presente na pasta
$name = if (Test-Path (Join-Path $here 'brazil_se_insights.html')) { 'Brazil Sales Engineering Insights' } else { 'Sales Engineering Insights' }
$desktop = [Environment]::GetFolderPath('Desktop')
$lnkPath = Join-Path $desktop ($name + '.lnk')

$ws = New-Object -ComObject WScript.Shell
$lnk = $ws.CreateShortcut($lnkPath)
$lnk.TargetPath = $py
if ($py -like '*\py.exe') { $lnk.Arguments = '-3 "' + $script + '"' } else { $lnk.Arguments = '"' + $script + '"' }
$lnk.WorkingDirectory = $here
$lnk.Description = 'Abre o painel em janela propria e atualiza os dados'
$edge = 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
if (Test-Path $edge) { $lnk.IconLocation = $edge + ',0' }
$lnk.Save()

Write-Host ''
Write-Host ("  OK  Atalho criado: " + $lnkPath) -ForegroundColor Green
if ($py -like '*pythonw*') {
  Write-Host '      Abre sem janela de console. Para ver o progresso da atualizacao, use o SEI_Desktop.bat.'
} else {
  Write-Host '      Uma janela de console aparece junto; é nela que o progresso da atualizacao e mostrado.'
}
Write-Host ''
Read-Host 'Enter para sair'
