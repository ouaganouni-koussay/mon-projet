param(
    [ValidateSet('All', 'GestionCabinetMedical')]
    [string]$Project = 'GestionCabinetMedical'
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$projectPython = Join-Path $repositoryRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) { throw 'Executez scripts\setup.ps1 avant les verifications.' }
$projectName = if ($Project -eq 'All') { 'GestionCabinetMedical' } else { $Project }
$projectDirectory = Join-Path $repositoryRoot "projects\$projectName"

Push-Location -LiteralPath $projectDirectory
try {
    & $projectPython manage.py check
    if ($LASTEXITCODE -ne 0) { throw "Configuration incorrecte pour $projectName." }
    & $projectPython manage.py makemigrations --check --dry-run
    if ($LASTEXITCODE -ne 0) { throw "Migrations non synchronisees pour $projectName." }
    & $projectPython manage.py test AccountApp AppointmentApp --noinput
    if ($LASTEXITCODE -ne 0) { throw "Tests en echec pour $projectName." }
} finally { Pop-Location }
Write-Host 'Les controles du cabinet medical ont reussi.'
