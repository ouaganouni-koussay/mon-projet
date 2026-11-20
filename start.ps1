param([ValidateRange(1024,65535)][int]$Port = 8001)

$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$projectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'

if (-not (Test-Path -LiteralPath $projectPython)) {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3.12 -m venv .venv
    } else {
        & python -m venv .venv
    }
    if ($LASTEXITCODE -ne 0) { throw 'Impossible de creer l environnement Python.' }
}

& $projectPython -m pip install --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Installation des dependances interrompue.' }
& $projectPython manage.py check
if ($LASTEXITCODE -ne 0) { throw 'La verification Django a echoue.' }
& $projectPython manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) { throw 'Les migrations ont echoue.' }

& $projectPython -c "import os, sys; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'monprojet.settings'); import django; django.setup(); from django.contrib.auth import get_user_model; sys.exit(0 if get_user_model().objects.filter(is_superuser=True, is_active=True).exists() else 2)"
if ($LASTEXITCODE -eq 2) {
    Write-Host 'Cree ton compte administrateur. Le mot de passe reste invisible pendant la saisie.'
    & $projectPython manage.py createsuperuser
    if ($LASTEXITCODE -ne 0) { throw 'Creation du compte interrompue.' }
} elseif ($LASTEXITCODE -ne 0) {
    throw 'Impossible de verifier le compte administrateur.'
}

Write-Host "Accueil : http://127.0.0.1:$Port/"
Write-Host "Administration : http://127.0.0.1:$Port/admin/"
& $projectPython manage.py runserver "127.0.0.1:$Port"
