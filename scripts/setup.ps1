param([switch]$SkipMigrations)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$venvDirectory = Join-Path $repositoryRoot '.venv'
$projectPython = Join-Path $venvDirectory 'Scripts\python.exe'

if (-not (Test-Path -LiteralPath $projectPython)) {
    if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
        throw 'Python 3.12 et le lanceur py sont requis pour preparer le cabinet.'
    }
    & py -3.12 -m venv $venvDirectory
    if ($LASTEXITCODE -ne 0) { throw 'Creation de l environnement Python 3.12 impossible.' }
}

& $projectPython -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else 1)"
if ($LASTEXITCODE -ne 0) { throw 'Le dossier .venv doit utiliser Python 3.12.' }
& $projectPython -m pip install --disable-pip-version-check -r (Join-Path $repositoryRoot 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Installation des dependances interrompue.' }

if (-not $SkipMigrations) {
    $projectDirectory = Join-Path $repositoryRoot 'projects\GestionCabinetMedical'
    Push-Location -LiteralPath $projectDirectory
    try {
        & $projectPython manage.py migrate --noinput
        if ($LASTEXITCODE -ne 0) { throw 'Migration interrompue pour GestionCabinetMedical.' }
    } finally { Pop-Location }
}

Write-Host 'Preparation terminee avec Python 3.12 dans .venv.'
Write-Host 'Pour demarrer le cabinet, executez scripts\start.ps1.'
