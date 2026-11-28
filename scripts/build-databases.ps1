$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectRoot
try {
    docker info --format '{{.OSType}}'
    if ($LASTEXITCODE -ne 0) { throw 'Start Docker Desktop with Linux containers first.' }
    docker compose --profile databases build mongodb
    if ($LASTEXITCODE -ne 0) { throw 'MongoDB runtime build failed. Check the Docker build output.' }
    Write-Output 'MongoDB practice image built. Open Database Playground to run a query.'
} finally { Pop-Location }
