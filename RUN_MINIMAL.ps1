# Run the six-command UIBC v1.4 review suite.
# This wrapper writes receipt.json in the repository root.
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
python .\run_minimal.py
exit $LASTEXITCODE
