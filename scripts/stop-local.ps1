$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$statePath = Join-Path $projectRoot 'data\local\csforge-server.json'
if (-not (Test-Path -LiteralPath $statePath)) {
    Write-Output 'No background server was recorded by this launcher.'
    exit 0
}
$serverState = Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json
if ($serverState.workspace -ne $projectRoot) { throw 'The server record belongs to another workspace.' }
$serverId = [int]$serverState.pid
if ($serverId -le 0) { throw 'Invalid recorded server PID.' }
$server = Get-CimInstance Win32_Process -Filter "ProcessId=$serverId"
if ($null -eq $server) {
    Remove-Item -LiteralPath $statePath
    Write-Output 'CSForge is already stopped.'
    exit 0
}
$expectedPython = Join-Path $projectRoot '.venv\Scripts\python.exe'
$expectedArguments = [regex]::Escape(' -u -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000') + '$'
$expectedStartedAt = [DateTimeOffset]::Parse($serverState.started_at).UtcDateTime
$creationDifference = [Math]::Abs(($server.CreationDate.ToUniversalTime() - $expectedStartedAt).TotalSeconds)
if ($server.ExecutablePath -ne $expectedPython -or $server.CommandLine -notmatch $expectedArguments -or $creationDifference -gt 10) {
    throw 'The recorded process no longer matches this CSForge server. Nothing was stopped.'
}
# The Windows venv redirector has a Python child. Verify it before stopping the owned tree.
$children = @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$serverId")
foreach ($child in $children) {
    if ($child.Name -ne 'python.exe' -or $child.CommandLine -notmatch $expectedArguments) {
        throw 'An unexpected child process was found. Nothing was stopped.'
    }
}
foreach ($child in $children) { Stop-Process -Id $child.ProcessId -ErrorAction SilentlyContinue }
Stop-Process -Id $serverId -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $statePath
Write-Output 'CSForge stopped. Double-click Start CSForge.cmd to open it again.'
