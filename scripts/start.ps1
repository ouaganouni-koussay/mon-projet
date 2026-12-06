param(
    [ValidateSet('GestionCabinetMedical', 'monprojet')]
    [string]$Project = 'GestionCabinetMedical',
    [int]$Port = 0
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$projectPython = Join-Path $repositoryRoot '.venv\Scripts\python.exe'
$projectDirectory = Join-Path $repositoryRoot "projects\$Project"
if (-not (Test-Path -LiteralPath $projectPython)) {
    throw 'Executez scripts\setup.ps1 pour preparer .venv.'
}
if ($Port -eq 0) { $Port = if ($Project -eq 'GestionCabinetMedical') { 8000 } else { 8001 } }
if ($Port -lt 1024 -or $Port -gt 65535) { throw 'Le port doit etre compris entre 1024 et 65535.' }

Push-Location -LiteralPath $projectDirectory
try {
    & $projectPython manage.py check
    if ($LASTEXITCODE -ne 0) { throw "Configuration incorrecte pour $Project." }
    Write-Host "$Project : http://127.0.0.1:$Port/"
    Write-Host "Administration : http://127.0.0.1:$Port/admin/"
    & $projectPython manage.py runserver "127.0.0.1:$Port"
    if ($LASTEXITCODE -ne 0) { throw "Le serveur $Project s'est arrete avec une erreur." }
} finally { Pop-Location }
