$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$localUv = Join-Path $PSScriptRoot '..\..\work\tools\uv.exe'
if (Test-Path -LiteralPath $localUv) {
    & $localUv run python configure_credentials.py
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & $localUv run python runtime.py --check
} else {
    & uv run python configure_credentials.py
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & uv run python runtime.py --check
}
