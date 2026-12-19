$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$localUv = Join-Path $PSScriptRoot '..\..\work\tools\uv.exe'
if (Test-Path -LiteralPath $localUv) { & $localUv run python researcher_agent.py }
else { & uv run python researcher_agent.py }
