$ErrorActionPreference = 'Stop'
$expectedPython = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '.venv\Scripts\python.exe'))
foreach ($role in @('researcher', 'communicator')) {
    $pidFile = Join-Path $PSScriptRoot "$role.pid"
    if (!(Test-Path -LiteralPath $pidFile)) { Write-Output "$role has no saved PID"; continue }
    $savedPid = [int](Get-Content -LiteralPath $pidFile)
    $agentProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $savedPid"
    if (!$agentProcess) { Write-Output "$role already stopped"; continue }
    if ($agentProcess.ExecutablePath -ne $expectedPython -or $agentProcess.CommandLine -notmatch "${role}_agent\.py") {
        throw "PID $savedPid no longer matches this project's $role process; refusing to stop it."
    }
    Stop-Process -Id $savedPid
    Write-Output "Stopped $role (PID $savedPid)"
}
