# Idempotent: point git at the tracked hooks in scripts/hooks (git for Windows runs the sh hook).
$ErrorActionPreference = 'Stop'
Set-Location (git rev-parse --show-toplevel)
git config core.hooksPath scripts/hooks
if ($LASTEXITCODE -ne 0) { exit 1 }
git update-index --add --chmod=+x scripts/hooks/pre-commit 2>$null
Write-Host 'hooks installed (core.hooksPath=scripts/hooks)'
