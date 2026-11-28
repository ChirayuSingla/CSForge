$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectRoot
try {
    docker info --format '{{.OSType}}'
    if ($LASTEXITCODE -ne 0) { throw 'Start Docker Desktop with Linux containers first.' }
    docker compose --profile runtimes build
    if ($LASTEXITCODE -ne 0) { throw 'Runtime build failed. Check the Docker build output.' }
    Write-Output 'Runtime images built. Use Refresh in Code Lab to detect them.'
} finally { Pop-Location }
