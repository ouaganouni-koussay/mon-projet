param([switch]$SkipMigrations)

$ErrorActionPreference = 'Stop'
$repositoryRoot = Split-Path -Parent $PSScriptRoot
$venvDirectory = Join-Path $repositoryRoot '.venv'
$projectPython = Join-Path $venvDirectory 'Scripts\python.exe'

if (-not (Test-Path -LiteralPath $projectPython)) {
    if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
        throw 'Python 3.12 et le lanceur py sont requis pour preparer les ateliers.'
    }
    & py -3.12 -m venv $venvDirectory
    if ($LASTEXITCODE -ne 0) { throw 'Creation de l environnement Python 3.12 impossible.' }
}

& $projectPython -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else 1)"
if ($LASTEXITCODE -ne 0) { throw 'Le dossier .venv doit utiliser Python 3.12.' }
& $projectPython -m pip install --disable-pip-version-check -r (Join-Path $repositoryRoot 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Installation des dependances interrompue.' }

if (-not $SkipMigrations) {
    foreach ($projectName in @('GestionCabinetMedical', 'monprojet')) {
        $projectDirectory = Join-Path $repositoryRoot "projects\$projectName"
        Push-Location -LiteralPath $projectDirectory
        try {
            & $projectPython manage.py migrate --noinput
            if ($LASTEXITCODE -ne 0) { throw "Migration interrompue pour $projectName." }
        } finally { Pop-Location }
    }
}

Write-Host 'Preparation terminee : Python 3.12 commun dans .venv.'
Write-Host 'Cabinet : scripts\start.ps1 -Project GestionCabinetMedical'
Write-Host 'Catalogue : scripts\start.ps1 -Project monprojet'
