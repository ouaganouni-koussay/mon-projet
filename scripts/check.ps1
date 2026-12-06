param(
    [ValidateSet('All', 'GestionCabinetMedical', 'monprojet')]
    [string]$Project = 'All'
)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$projectPython = Join-Path $repositoryRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) { throw 'Executez scripts\setup.ps1 avant les verifications.' }
$projectNames = if ($Project -eq 'All') { @('GestionCabinetMedical','monprojet') } else { @($Project) }

foreach ($projectName in $projectNames) {
    $projectDirectory = Join-Path $repositoryRoot "projects\$projectName"
    Push-Location -LiteralPath $projectDirectory
    try {
        Write-Host "Verification : $projectName"
        & $projectPython manage.py check
        if ($LASTEXITCODE -ne 0) { throw "Configuration incorrecte : $projectName." }
        & $projectPython manage.py makemigrations --check --dry-run
        if ($LASTEXITCODE -ne 0) { throw "Migrations non synchronisees : $projectName." }
        [string[]]$testLabels = if ($projectName -eq 'GestionCabinetMedical') { @('AccountApp','AppointmentApp') } else { @('catalog') }
        & $projectPython manage.py test @testLabels --noinput
        if ($LASTEXITCODE -ne 0) { throw "Tests en echec : $projectName." }
    } finally { Pop-Location }
}
Write-Host 'Tous les controles demandes ont reussi.'
